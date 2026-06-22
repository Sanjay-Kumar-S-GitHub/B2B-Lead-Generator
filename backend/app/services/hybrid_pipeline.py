import asyncio
from typing import List
from app.schemas.icp import ICP
from app.schemas.company import Company
from app.services.company_enrichment import CompanyEnrichmentService
from app.services.company_ranker import CompanyRanker

class HybridPipelineService:
    def __init__(self):
        self.enricher = CompanyEnrichmentService()
        self.ranker = CompanyRanker()

    async def score_batch(self, icp: ICP, companies: List[Company]) -> List[Company]:
        if not companies:
            return []
            
        # 1. Enrich all companies concurrently
        tasks = [self.enricher.enrich(c) for c in companies]
        enriched_companies = await asyncio.gather(*tasks)
        
        # 2. Rank enriched companies
        ranked_companies = self.ranker.rank_companies(icp, list(enriched_companies))
        return ranked_companies
