import asyncio
import aiohttp
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from app.schemas.company import Company

class CompanyEnrichmentService:
    def __init__(self):
        self.paths_to_scrape = ["/", "/about", "/about-us", "/services", "/products"]
        self.timeout = aiohttp.ClientTimeout(total=5.0)

    async def _fetch_page(self, session: aiohttp.ClientSession, url: str) -> str:
        try:
            async with session.get(url, timeout=self.timeout) as response:
                if response.status == 200:
                    html = await response.text()
                    return self._extract_text(html)
        except Exception:
            pass
        return ""

    def _extract_text(self, html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove unwanted elements
        for element in soup(["nav", "footer", "header", "script", "style", "noscript"]):
            element.decompose()
            
        # Optional: remove elements by class or id commonly used for cookie banners/privacy
        for element in soup.find_all(class_=lambda c: c and any(x in c.lower() for x in ["cookie", "privacy", "banner", "menu", "nav"])):
            element.decompose()

        # Extract text
        text = soup.get_text(separator=" ", strip=True)
        return text

    async def enrich(self, company: Company) -> Company:
        if not company.website:
            return company

        base_url = company.website.rstrip("/")
        if not base_url.startswith("http"):
            base_url = "http://" + base_url

        extracted_texts = []
        async with aiohttp.ClientSession() as session:
            tasks = []
            for path in self.paths_to_scrape:
                url = urljoin(base_url, path)
                tasks.append(self._fetch_page(session, url))
            
            results = await asyncio.gather(*tasks)
            for res in results:
                if res and res not in extracted_texts:
                    extracted_texts.append(res)
                    
        # Combine texts and limit size
        combined_text = " ".join(extracted_texts)
        # Simple deduplication or truncation can be done here. Limit to ~5000 chars to avoid massive embeddings.
        company.website_text = combined_text[:5000]
        
        return company
