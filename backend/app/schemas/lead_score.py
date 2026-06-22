from pydantic import BaseModel
from typing import List

class LeadScore(BaseModel):
    score: int
    confidence: float
    strengths: List[str]
    weaknesses: List[str]
    reasons: List[str]
