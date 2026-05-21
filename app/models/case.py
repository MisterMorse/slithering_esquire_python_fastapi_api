from beanie import Document, PydanticObjectId
from pydantic import BaseModel


class Case(BaseModel):
    id: PydanticObjectId
    state: str
    title: str
    bank: str
    plaintiff: str
    county: str
    caseId: str

class CaseTitleRequestBody(BaseModel):
    title: str

class CaseTitleComponents(BaseModel):
    bank: str
    plaintiff: str
    county: str

class CaseDocument(Document):
    state: str
    title: str
    bank: str
    plaintiff: str
    county: str
    caseId: str

    class Settings:
        name = "cases"
