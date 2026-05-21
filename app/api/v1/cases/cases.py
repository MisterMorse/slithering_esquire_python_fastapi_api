import json
from fastapi import APIRouter, Request

from app.models.case import Case, CaseTitleRequestBody, CaseTitleComponents

router = APIRouter()

@router.get(
    "",
    response_description="List all cases",
    response_model=list[ Case ]
)
async def list_cases(request: Request):
    cases = request.app.state.clientMongoDB[ "slithering_esquire" ].get_collection("cases")
    cursor = cases.find({})
    return await cursor.to_list()

@router.post(
    "/processOne",
    response_description="Process a case",
    response_model=CaseTitleComponents
)
async def process_case(request: Request, title: CaseTitleRequestBody):
    cases = await list_cases(request)
    training_data = []
    for case in cases:
        training_case = {
            "text": case[ "title" ],
            "extracted": {
                "bank": case[ "bank" ],
                "plaintiff": case[ "plaintiff" ],
                "county": case[ "county" ]
            }
        }
        training_data.append(training_case)
    messages=[
        { "role": "system", "content": "Extract fields from the string into a structured JSON format." }
    ]
    for entry in training_data:
        messages.append({ "role": "user", "content": entry[ "text" ] })
        messages.append({ "role": "assistant", "content": json.dumps(entry[ "extracted" ]) })
    messages.append({ "role": "user", "content": title.title })
    response = request.app.state.clientOpenAI.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages
    )
    raw_response = response.choices[ 0 ].message.content
    clean_response = json.loads(raw_response)
    return clean_response
