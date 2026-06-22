from app.schemas.icp import ICP

class ICPEmbeddingService:
    @staticmethod
    def icp_to_text(icp: ICP) -> str:
        parts = []
        
        if icp.industries or icp.sub_industries:
            inds = ", ".join(icp.industries + icp.sub_industries)
            parts.append(f"Target companies operate in {inds}.")
            
        if icp.buyer_personas or icp.decision_makers:
            buyers = ", ".join(icp.buyer_personas + icp.decision_makers)
            parts.append(f"Target buyers include {buyers}.")
            
        if icp.pain_points:
            pains = ", ".join(icp.pain_points)
            parts.append(f"Pain points include {pains}.")
            
        if icp.keywords or icp.buying_triggers:
            keys = ", ".join(icp.keywords + icp.buying_triggers)
            parts.append(f"Relevant business areas and triggers include {keys}.")
            
        return " ".join(parts)
