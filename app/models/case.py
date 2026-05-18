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

class CaseDocument(Document):
    state: str
    title: str
    bank: str
    plaintiff: str
    county: str
    caseId: str

    class Settings:
        name = "cases"
