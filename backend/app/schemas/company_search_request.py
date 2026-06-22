from pydantic import BaseModel
from app.schemas.icp import ICP

class CompanySearchRequest(BaseModel):
    location: str
    icp: ICP
