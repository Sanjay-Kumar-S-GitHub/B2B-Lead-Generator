import asyncio
from typing import List
from app.schemas.icp import ICP
from app.schemas.company import Company
from app.services.query_generator import QueryGenerator
from app.services.deduplication import Deduplicator
from app.services.connectors.google_connector import GoogleConnector
from app.services.connectors.indiamart_connector import IndiaMartConnector
from app.services.connectors.justdial_connector import JustdialConnector
from app.services.connectors.apollo_connector import ApolloConnector

class CompanyDiscoveryService:
    def __init__(self):
        self.query_generator = QueryGenerator()
        self.deduplicator = Deduplicator()
        self.connectors = [
            GoogleConnector(),
            IndiaMartConnector(),
            JustdialConnector(),
            ApolloConnector()
        ]

    async def discover(self, location: str, icp: ICP) -> List[Company]:
        # 1. Generate Queries
        queries = self.query_generator.generate(location, icp)
        
        # 2. Run all connectors for all queries concurrently
        tasks = []
        for connector in self.connectors:
            for query in queries:
                tasks.append(connector.search(query, location))
                
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 3. Collect Results
        all_companies = []
        for res in results:
            if isinstance(res, list):
                all_companies.extend(res)
            elif isinstance(res, Exception):
                # Log error in production
                print(f"Connector failed: {res}")
                
        # 4. Normalization is inherently done in the mock connectors right now,
        # but in a real scenario we would normalize the raw JSON here using Normalizer.
                
        # 5. Deduplicate
        unique_companies = self.deduplicator.deduplicate(all_companies)
        
        return unique_companies
