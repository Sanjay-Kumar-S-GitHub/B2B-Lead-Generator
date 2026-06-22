from pydantic import BaseModel
from typing import List
from app.schemas.icp import ICP
from app.schemas.company import Company

class SingleLeadScoreRequest(BaseModel):
    icp: ICP
    company: Company

class BatchLeadScoreRequest(BaseModel):
    icp: ICP
    companies: List[Company]
