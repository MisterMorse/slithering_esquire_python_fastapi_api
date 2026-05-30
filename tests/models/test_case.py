import pytest
from beanie import PydanticObjectId
from pydantic import ValidationError

from app.models.case import Case, CaseDocument, CaseTitleComponents, CaseTitleRequestBody

VALID_CASE_DATA = {
    "id": "6a173ba81e12458c8292e5ed",
    "state": "IL",
    "title": "Midland Funding LLC v. Jane Doe, Cook County, Case #2026-SC-000001",
    "bank": "Midland Funding LLC",
    "plaintiff": "Jane Doe",
    "county": "Cook",
    "caseId": "2026-SC-000001",
}

VALID_CASE_DOCUMENT_DATA = {
    "state": VALID_CASE_DATA["state"],
    "title": VALID_CASE_DATA["title"],
    "bank": VALID_CASE_DATA["bank"],
    "plaintiff": VALID_CASE_DATA["plaintiff"],
    "county": VALID_CASE_DATA["county"],
    "caseId": VALID_CASE_DATA["caseId"],
}

VALID_CASE_TITLE_COMPONENTS_DATA = {
    "bank": VALID_CASE_DATA["bank"],
    "plaintiff": VALID_CASE_DATA["plaintiff"],
    "county": VALID_CASE_DATA["county"],
}

VALID_CASE_TITLE_REQUEST_BODY_DATA = {
    "title": VALID_CASE_DATA["title"],
}

def test_case_accepts_valid_data():
    case = Case(**VALID_CASE_DATA)

    assert isinstance(case.id, PydanticObjectId)
    assert str(case.id) == VALID_CASE_DATA["id"]
    assert case.state == VALID_CASE_DATA["state"]
    assert case.title == VALID_CASE_DATA["title"]
    assert case.bank == VALID_CASE_DATA["bank"]
    assert case.plaintiff == VALID_CASE_DATA["plaintiff"]
    assert case.county == VALID_CASE_DATA["county"]
    assert case.caseId == VALID_CASE_DATA["caseId"]

def test_case_json_dump_matches_input():
    case = Case(**VALID_CASE_DATA)
    dumped_case = case.model_dump(mode="json")

    assert dumped_case == VALID_CASE_DATA

def test_case_rejects_invalid_id():
    invalid_case_data = VALID_CASE_DATA | { "id": "not-an-object-id" }

    with pytest.raises(ValidationError) as error:
        Case(**invalid_case_data)

    assert error.value.errors()[ 0 ][ "loc" ] == ("id",)

@pytest.mark.parametrize("field", VALID_CASE_DATA.keys())
def test_case_requires_all_fields(field):
    incomplete_case_data = VALID_CASE_DATA.copy()
    incomplete_case_data.pop(field)

    with pytest.raises(ValidationError) as error:
        Case(**incomplete_case_data)

    assert error.value.errors()[ 0 ][ "loc" ] == (field,)

def test_case_title_request_body_accepts_valid_data():
    request_body = CaseTitleRequestBody(**VALID_CASE_TITLE_REQUEST_BODY_DATA)

    assert request_body.title == VALID_CASE_TITLE_REQUEST_BODY_DATA["title"]

def test_case_title_request_body_json_dump_matches_input():
    request_body = CaseTitleRequestBody(**VALID_CASE_TITLE_REQUEST_BODY_DATA)

    assert request_body.model_dump(mode="json") == VALID_CASE_TITLE_REQUEST_BODY_DATA

def test_case_title_request_body_requires_title():
    with pytest.raises(ValidationError) as error:
        CaseTitleRequestBody()

    assert error.value.errors()[0]["loc"] == ("title",)

def test_case_title_components_accepts_valid_data():
    components = CaseTitleComponents(**VALID_CASE_TITLE_COMPONENTS_DATA)

    assert components.bank == VALID_CASE_TITLE_COMPONENTS_DATA["bank"]
    assert components.plaintiff == VALID_CASE_TITLE_COMPONENTS_DATA["plaintiff"]
    assert components.county == VALID_CASE_TITLE_COMPONENTS_DATA["county"]

def test_case_title_components_json_dump_matches_input():
    components = CaseTitleComponents(**VALID_CASE_TITLE_COMPONENTS_DATA)

    assert components.model_dump(mode="json") == VALID_CASE_TITLE_COMPONENTS_DATA

@pytest.mark.parametrize("field", VALID_CASE_TITLE_COMPONENTS_DATA.keys())
def test_case_title_components_requires_all_fields(field):
    incomplete_components_data = VALID_CASE_TITLE_COMPONENTS_DATA.copy()
    incomplete_components_data.pop(field)

    with pytest.raises(ValidationError) as error:
        CaseTitleComponents(**incomplete_components_data)

    assert error.value.errors()[ 0 ][ "loc" ] == (field,)

def test_case_document_accepts_valid_data(monkeypatch):
    monkeypatch.setattr(
        CaseDocument,
        "get_pymongo_collection",
        classmethod(lambda cls: None),
    )

    case_document = CaseDocument(**VALID_CASE_DOCUMENT_DATA)

    assert case_document.state == VALID_CASE_DOCUMENT_DATA[ "state" ]
    assert case_document.title == VALID_CASE_DOCUMENT_DATA[ "title" ]
    assert case_document.bank == VALID_CASE_DOCUMENT_DATA[ "bank" ]
    assert case_document.plaintiff == VALID_CASE_DOCUMENT_DATA[ "plaintiff" ]
    assert case_document.county == VALID_CASE_DOCUMENT_DATA[ "county" ]
    assert case_document.caseId == VALID_CASE_DOCUMENT_DATA[ "caseId" ]

def test_case_document_json_dump_matches_input(monkeypatch):
    monkeypatch.setattr(
        CaseDocument,
        "get_pymongo_collection",
        classmethod(lambda cls: None),
    )

    case_document = CaseDocument(**VALID_CASE_DOCUMENT_DATA)
    dumped_case_document = case_document.model_dump(mode="json", exclude={ "id" })

    assert dumped_case_document == VALID_CASE_DOCUMENT_DATA

@pytest.mark.parametrize("field", VALID_CASE_DOCUMENT_DATA.keys())
def test_case_document_requires_all_fields(field):
    incomplete_case_document_data = VALID_CASE_DOCUMENT_DATA.copy()
    incomplete_case_document_data.pop(field)

    with pytest.raises(ValidationError) as error:
        CaseDocument(**incomplete_case_document_data)

    assert error.value.errors()[ 0 ][ "loc" ] == (field,)

def test_case_document_uses_cases_collection_name():
    assert CaseDocument.Settings.name == "cases"
