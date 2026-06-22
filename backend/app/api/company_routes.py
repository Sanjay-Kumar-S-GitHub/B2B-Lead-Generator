from fastapi import APIRouter, Depends
from typing import List
from app.schemas.company import Company
from app.schemas.company_search_request import CompanySearchRequest
from app.services.company_discovery import CompanyDiscoveryService

router = APIRouter()

def get_company_discovery_service() -> CompanyDiscoveryService:
    return CompanyDiscoveryService()

@router.post("/discover-companies", response_model=List[Company])
async def discover_companies(
    request: CompanySearchRequest,
    discovery_service: CompanyDiscoveryService = Depends(get_company_discovery_service)
):
    """
    Discovers companies based on Location and Ideal Customer Profile (ICP).
    """
    companies = await discovery_service.discover(request.location, request.icp)
    return companies
