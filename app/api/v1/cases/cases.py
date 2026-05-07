from fastapi import APIRouter, Request

from app.models.case import Case


router = APIRouter()

@router.get(
    "",
    response_description="List all cases",
    response_model=list[ Case ]
)
async def list_cases(request: Request):
    cases = request.app.state.client[ "slithering_esquire" ].get_collection("cases")
    cursor = cases.find({})
    return await cursor.to_list()
