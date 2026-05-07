from beanie import Document


class Case(Document):
    state: str
    title: str
    bank: str
    plaintiff: str
    county: str
    caseId: str

    class Settings:
        name = "cases"
