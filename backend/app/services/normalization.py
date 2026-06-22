from typing import Any, Dict
from app.schemas.company import Company

class Normalizer:
    """
    Normalizes data from various sources into the standard Company schema.
    """
    
    # Mapping of raw Google Places types/categories to normalized industries
    INDUSTRY_MAPPING = {
        "industrial_equipment_supplier": "manufacturing",
        "machine_shop": "manufacturing",
        "automation_company": "industrial automation",
        "software_company": "technology",
        "finance": "banking",
        "bank": "banking",
        "store": "retail",
        # Add more as needed
    }

    @staticmethod
    def normalize_industry(raw_industry: str) -> str:
        """
        Normalizes a raw industry/category string.
        """
        if not raw_industry:
            return "unknown"
            
        normalized = raw_industry.lower().replace(" ", "_")
        return Normalizer.INDUSTRY_MAPPING.get(normalized, raw_industry.replace("_", " "))

    @staticmethod
    def normalize(raw_data: Dict[str, Any], source: str) -> Company:
        """
        Generic normalization for legacy/mock sources.
        """
        return Company(
            company_name=str(raw_data.get("company_name") or raw_data.get("name") or ""),
            industry=Normalizer.normalize_industry(str(raw_data.get("industry") or "")),
            location=str(raw_data.get("location") or ""),
            website=raw_data.get("website") or None,
            address=raw_data.get("address") or None,
            google_place_id=raw_data.get("google_place_id") or None,
            source=source
        )
