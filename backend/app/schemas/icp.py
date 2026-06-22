from pydantic import BaseModel

class CompanySize(BaseModel):
    min_employees: int
    max_employees: int

class ICP(BaseModel):
    industries: list[str]
    sub_industries: list[str]
    company_size: CompanySize
    buyer_personas: list[str]
    decision_makers: list[str]
    pain_points: list[str]
    buying_triggers: list[str]
    keywords: list[str]
    negative_icp: list[str]
