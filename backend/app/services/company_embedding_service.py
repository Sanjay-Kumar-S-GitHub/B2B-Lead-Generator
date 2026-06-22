from app.schemas.company import Company

class CompanyEmbeddingService:
    @staticmethod
    def company_to_text(company: Company) -> str:
        parts = []
        
        parts.append(f"{company.company_name} is a {company.industry} company located in {company.location}.")
        
        if company.google_categories:
            cats = ", ".join(company.google_categories)
            parts.append(f"Business categories include {cats}.")
            
        if company.website_text:
            parts.append(f"Company description: {company.website_text}")
            
        return " ".join(parts)
