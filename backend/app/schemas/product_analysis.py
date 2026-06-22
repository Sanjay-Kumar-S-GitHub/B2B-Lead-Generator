from pydantic import BaseModel

class ProductAnalysis(BaseModel):
    product_category: str
    product_type: str
    core_capabilities: list[str]
    problems_solved: list[str]
    business_benefits: list[str]
    primary_users: list[str]
    deployment_model: str
    target_use_cases: list[str]
