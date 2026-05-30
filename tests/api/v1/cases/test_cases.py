import asyncio
import json
from types import SimpleNamespace

from fastapi import APIRouter
from fastapi.routing import APIRoute

from app.api.v1.cases.cases import list_cases, process_case, router
from app.models.case import CaseTitleRequestBody


CASE_RECORDS = [
    {
        "_id": "6a173ba81e12458c8292e5ed",
        "state": "IL",
        "title": "Midland Funding LLC v. Jane Doe, Cook County",
        "bank": "Midland Funding LLC",
        "plaintiff": "Jane Doe",
        "county": "Cook",
        "caseId": "2026-SC-000001",
    },
    {
        "_id": "6a173ba81e12458c8292e5ee",
        "state": "IL",
        "title": "Capital One v. John Smith, Kane County",
        "bank": "Capital One",
        "plaintiff": "John Smith",
        "county": "Kane",
        "caseId": "2026-SC-000002",
    },
]

class FakeCursor:
    def __init__(self, documents):
        self.documents = documents
        self.to_list_called = False

    async def to_list(self):
        self.to_list_called = True
        return self.documents

class FakeCollection:
    def __init__(self, documents):
        self.cursor = FakeCursor(documents)
        self.find_filter = None

    def find(self, find_filter):
        self.find_filter = find_filter
        return self.cursor

class FakeDatabase:
    def __init__(self, documents):
        self.collection = FakeCollection(documents)
        self.collection_name = None

    def get_collection(self, name):
        self.collection_name = name
        return self.collection

class FakeMongoClient:
    def __init__(self, documents):
        self.database = FakeDatabase(documents)
        self.database_name = None

    def __getitem__(self, name):
        self.database_name = name
        return self.database

class FakeCompletions:
    def __init__(self, content):
        self.content = content
        self.model = None
        self.messages = None

    def create(self, model, messages):
        self.model = model
        self.messages = messages
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=self.content),
                ),
            ],
        )

class FakeOpenAIClient:
    def __init__(self, content):
        self.completions = FakeCompletions(content)
        self.chat = SimpleNamespace(completions=self.completions)

def build_request(mongo_client=None, openai_client=None):
    return SimpleNamespace(
        app=SimpleNamespace(
            state=SimpleNamespace(
                clientMongoDB=mongo_client,
                clientOpenAI=openai_client,
            ),
        ),
    )


def test_cases_router_is_api_router():
    assert isinstance(router, APIRouter)

def test_cases_router_registers_expected_routes():
    route_paths = {
        route.path
        for route in router.routes
        if isinstance(route, APIRoute)
    }

    assert "" in route_paths

def test_list_cases_route_accepts_get_only():
    route = next(
        route
        for route in router.routes
        if isinstance(route, APIRoute) and route.path == "" and route.name == "list_cases"
    )

    assert route.methods == {"GET"}

def test_process_case_route_accepts_post_only():
    route = next(
        route
        for route in router.routes
        if isinstance(route, APIRoute) and route.path == "" and route.name == "process_case"
    )

    assert route.methods == {"POST"}

def test_list_cases_returns_all_cases_from_mongo_collection():
    mongo_client = FakeMongoClient(CASE_RECORDS)
    request = build_request(mongo_client=mongo_client)

    result = asyncio.run(list_cases(request))

    assert result == CASE_RECORDS
    assert mongo_client.database_name == "slithering_esquire"
    assert mongo_client.database.collection_name == "cases"
    assert mongo_client.database.collection.find_filter == {}
    assert mongo_client.database.collection.cursor.to_list_called

def test_process_case_returns_components_from_openai_response():
    openai_content = json.dumps(
        {
            "bank": "Discover Bank",
            "plaintiff": "Mary Johnson",
            "county": "DuPage",
        },
    )
    mongo_client = FakeMongoClient(CASE_RECORDS)
    openai_client = FakeOpenAIClient(openai_content)
    request = build_request(mongo_client=mongo_client, openai_client=openai_client)
    title = CaseTitleRequestBody(title="Discover Bank v. Mary Johnson, DuPage County")

    result = asyncio.run(process_case(request, title))

    assert result == {
        "bank": "Discover Bank",
        "plaintiff": "Mary Johnson",
        "county": "DuPage",
    }
    assert openai_client.completions.model == "gpt-3.5-turbo"

def test_process_case_sends_training_messages_and_requested_title():
    openai_client = FakeOpenAIClient(
        json.dumps(
            {
                "bank": "Discover Bank",
                "plaintiff": "Mary Johnson",
                "county": "DuPage",
            },
        ),
    )
    request = build_request(
        mongo_client=FakeMongoClient(CASE_RECORDS),
        openai_client=openai_client,
    )
    title = CaseTitleRequestBody(title="Discover Bank v. Mary Johnson, DuPage County")

    asyncio.run(process_case(request, title))

    assert openai_client.completions.messages == [
        {
            "role": "system",
            "content": "Extract fields from the string into a structured JSON format.",
        },
        {"role": "user", "content": CASE_RECORDS[0]["title"]},
        {
            "role": "assistant",
            "content": json.dumps(
                {
                    "bank": CASE_RECORDS[0]["bank"],
                    "plaintiff": CASE_RECORDS[0]["plaintiff"],
                    "county": CASE_RECORDS[0]["county"],
                },
            ),
        },
        {"role": "user", "content": CASE_RECORDS[1]["title"]},
        {
            "role": "assistant",
            "content": json.dumps(
                {
                    "bank": CASE_RECORDS[1]["bank"],
                    "plaintiff": CASE_RECORDS[1]["plaintiff"],
                    "county": CASE_RECORDS[1]["county"],
                },
            ),
        },
        {"role": "user", "content": title.title},
    ]
