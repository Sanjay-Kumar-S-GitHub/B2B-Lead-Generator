from app.schemas.icp import ICP
from app.schemas.company import Company

class RuleScorer:
    @staticmethod
    def score(icp: ICP, company: Company) -> float:
        score = 0.0
        
        # Industry Match (Max 25 pts)
        icp_industries = [i.lower() for i in icp.industries + icp.sub_industries]
        if company.industry.lower() in icp_industries:
            score += 25.0
        else:
            # Partial match check
            for ind in icp_industries:
                if ind in company.industry.lower() or company.industry.lower() in ind:
                    score += 15.0
                    break
        
        # Google Category Match (Max 25 pts)
        if company.google_categories:
            cat_match_count = 0
            for cat in company.google_categories:
                cat_clean = cat.lower().replace("_", " ")
                if any(ind in cat_clean for ind in icp_industries):
                    cat_match_count += 1
            if cat_match_count > 0:
                score += min(25.0, cat_match_count * 10.0)
                
        # Keyword Match in Website Text (Max 30 pts)
        if company.website_text:
            text_lower = company.website_text.lower()
            keyword_hits = 0
            all_keywords = icp.keywords + icp.pain_points + icp.buying_triggers + icp.buyer_personas + icp.decision_makers
            for kw in all_keywords:
                if kw.lower() in text_lower:
                    keyword_hits += 1
            score += min(30.0, keyword_hits * 5.0)
            
        # Location/Base Fit (Max 20 pts)
        # Simply having a valid website and physical address increases legitimacy for B2B
        if company.website:
            score += 10.0
        if company.address:
            score += 10.0
            
        return min(100.0, score)
