from typing import List
from app.services.connectors.base_connector import BaseConnector
from app.schemas.company import Company

class JustdialConnector(BaseConnector):
    async def search(self, query: str, location: str) -> List[Company]:
        # MOCK IMPLEMENTATION
        return [
            Company(
                company_name="XYZ Automation",
                industry="Industrial Automation",
                location=location,
                website=None,
                source="justdial"
            )
        ]
