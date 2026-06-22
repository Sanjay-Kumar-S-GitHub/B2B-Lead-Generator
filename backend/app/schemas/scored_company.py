from pydantic import BaseModel
from typing import List

class ScoredCompany(BaseModel):
    company_name: str
    score: int
    confidence: float
    strengths: List[str]
    weaknesses: List[str]
    reasons: List[str]
