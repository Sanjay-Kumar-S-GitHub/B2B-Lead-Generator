from pydantic import BaseModel
from typing import List
from app.schemas.company import Company

class CompanySearchResponse(BaseModel):
    companies: List[Company]
