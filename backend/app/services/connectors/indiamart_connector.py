from typing import List
from app.services.connectors.base_connector import BaseConnector
from app.schemas.company import Company

class IndiaMartConnector(BaseConnector):
    async def search(self, query: str, location: str) -> List[Company]:
        # MOCK IMPLEMENTATION
        return [
            Company(
                company_name="ABC Industries Pvt Ltd",
                industry="Manufacturing",
                location=location,
                website="https://abc-indiamart.com",
                source="indiamart"
            )
        ]
