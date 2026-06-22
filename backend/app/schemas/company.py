from pydantic import BaseModel
from typing import Optional

class Company(BaseModel):
    company_name: str
    industry: str
    location: str
    website: Optional[str] = None
    address: Optional[str] = None
    google_place_id: Optional[str] = None
    source: str
    google_categories: list[str] = []
    website_text: str = ""
    embedding_score: float = 0.0
    rule_score: float = 0.0
    final_score: float = 0.0
