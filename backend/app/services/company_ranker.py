from sklearn.metrics.pairwise import cosine_similarity
from app.schemas.icp import ICP
from app.schemas.company import Company
from app.services.embedding_service import EmbeddingService
from app.services.rule_scorer import RuleScorer
import numpy as np
from typing import List

class CompanyRanker:
    def __init__(self):
        self.embedding_service = EmbeddingService()

    def rank_companies(self, icp: ICP, companies: List[Company]) -> List[Company]:
        if not companies:
            return []
            
        icp_embedding = self.embedding_service.generate_icp_embedding(icp)
        
        for company in companies:
            # 1. Compute Rule Score
            company.rule_score = RuleScorer.score(icp, company)
            
            # 2. Compute Embedding Score
            company_embedding = self.embedding_service.generate_company_embedding(company)
            
            similarity = cosine_similarity([icp_embedding], [company_embedding])[0][0]
            # Convert [-1, 1] to [0, 100] approximately, or just max(0, sim * 100)
            company.embedding_score = max(0.0, similarity * 100.0)
            
            # 3. Final Score
            company.final_score = round(0.5 * company.rule_score + 0.5 * company.embedding_score, 1)
            
        # 4. Sort
        companies.sort(key=lambda x: x.final_score, reverse=True)
        return companies
