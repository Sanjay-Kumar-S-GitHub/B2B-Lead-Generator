import httpx
from typing import List
from app.services.connectors.base_connector import BaseConnector
from app.schemas.company import Company
from app.config import settings
from app.services.normalization import Normalizer

class GoogleConnector(BaseConnector):
    def __init__(self):
        self.api_key = settings.google_places_api_key
        self.url = "https://places.googleapis.com/v1/places:searchText"

    async def search(self, query: str, location: str) -> List[Company]:
        if not self.api_key or self.api_key == "YOUR_GOOGLE_PLACES_API_KEY_HERE":
            print("Google Places API Key missing or invalid. Returning empty list.")
            return []

        # The query should incorporate the location naturally
        search_query = f"{query} in {location}"

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.websiteUri,places.primaryType,places.types"
        }
        
        payload = {
            "textQuery": search_query,
            "maxResultCount": 10
        }

        companies = []
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.url, headers=headers, json=payload, timeout=10.0)
                response.raise_for_status()
                data = response.json()
                
                places = data.get("places", [])
                for place in places:
                    name = place.get("displayName", {}).get("text", "Unknown")
                    address = place.get("formattedAddress", "")
                    website = place.get("websiteUri", None)
                    place_id = place.get("id", "")
                    
                    types = place.get("types", [])
                    primary_type = place.get("primaryType")
                    if not primary_type:
                        primary_type = types[0] if types else "unknown"
                        
                    normalized_industry = Normalizer.normalize_industry(primary_type)
                        
                    companies.append(
                        Company(
                            company_name=name,
                            industry=normalized_industry,
                            location=location,
                            website=website,
                            address=address,
                            google_place_id=place_id,
                            source="google",
                            google_categories=types
                        )
                    )
            except httpx.HTTPStatusError as e:
                print(f"Google Places API returned error status: {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                print(f"Network error while connecting to Google Places API: {e}")
            except Exception as e:
                print(f"Unexpected error in Google Connector: {e}")

        return companies
