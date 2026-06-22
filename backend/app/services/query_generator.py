from typing import List
from app.schemas.icp import ICP

class QueryGenerator:
    """
    Generates search queries based on Location and ICP data.
    """
    def generate(self, location: str, icp: ICP) -> List[str]:
        queries = []
        
        # Combine industries, sub_industries, and keywords
        terms = icp.industries + icp.sub_industries + icp.keywords
        
        # Deduplicate terms and filter empty
        terms = list(set([term.strip() for term in terms if term.strip()]))
        
        for term in terms:
            queries.append(f"{term} companies in {location}")
            
        return queries
