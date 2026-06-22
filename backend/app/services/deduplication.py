import re
from typing import List
from app.schemas.company import Company

class Deduplicator:
    """
    Handles deduplication of Company records by merging similar names.
    """
    
    @staticmethod
    def normalize_name(name: str) -> str:
        """
        Cleans the company name by lowercasing and removing common corporate suffixes
        to help in duplicate detection.
        """
        name = name.lower().strip()
        # Remove punctuation
        name = re.sub(r'[^\w\s]', '', name)
        # Remove common suffixes
        suffixes = [r'\bpvt\b', r'\bltd\b', r'\bprivate\b', r'\blimited\b', r'\binc\b', r'\bllc\b', r'\bcorp\b']
        for suffix in suffixes:
            name = re.sub(suffix, '', name)
        # Remove extra spaces
        name = re.sub(r'\s+', ' ', name).strip()
        return name

    @staticmethod
    def is_duplicate(name1: str, name2: str) -> bool:
        """
        Checks if two names are likely the same company.
        """
        norm1 = Deduplicator.normalize_name(name1)
        norm2 = Deduplicator.normalize_name(name2)
        return norm1 == norm2 and len(norm1) > 0

    @staticmethod
    def merge_records(companies: List[Company]) -> Company:
        """
        Merges a list of duplicate company records into a single record.
        Prioritizes the first company, but fills in missing websites.
        """
        if not companies:
            raise ValueError("Cannot merge empty list of companies.")
            
        base_company = companies[0]
        merged_website = base_company.website
        merged_address = base_company.address
        merged_place_id = base_company.google_place_id
        
        # Collect sources
        sources = set([c.source for c in companies])
        merged_source = ", ".join(sorted(list(sources)))
        
        for c in companies[1:]:
            if not merged_website and c.website:
                merged_website = c.website
            if not merged_address and c.address:
                merged_address = c.address
            if not merged_place_id and c.google_place_id:
                merged_place_id = c.google_place_id
                
        return Company(
            company_name=base_company.company_name, # Keep the first format found
            industry=base_company.industry,
            location=base_company.location,
            website=merged_website,
            address=merged_address,
            google_place_id=merged_place_id,
            source=merged_source
        )

    def deduplicate(self, companies: List[Company]) -> List[Company]:
        """
        Main method to deduplicate a list of companies.
        """
        unique_groups = [] # List of lists of duplicates
        
        for company in companies:
            found_group = False
            for group in unique_groups:
                # Compare with the first company in the group
                if self.is_duplicate(company.company_name, group[0].company_name):
                    group.append(company)
                    found_group = True
                    break
            
            if not found_group:
                unique_groups.append([company])
                
        # Merge each group
        return [self.merge_records(group) for group in unique_groups]
