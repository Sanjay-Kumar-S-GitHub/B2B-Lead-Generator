from abc import ABC, abstractmethod
from typing import List
from app.schemas.company import Company

class BaseConnector(ABC):
    """
    Abstract base class for all data connectors.
    """
    
    @abstractmethod
    async def search(self, query: str, location: str) -> List[Company]:
        """
        Executes a search using the specific connector's data source.
        """
        pass
