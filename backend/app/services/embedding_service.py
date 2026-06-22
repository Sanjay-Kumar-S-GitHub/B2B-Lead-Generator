from sentence_transformers import SentenceTransformer
from app.schemas.icp import ICP
from app.schemas.company import Company
from app.services.icp_embedding_service import ICPEmbeddingService
from app.services.company_embedding_service import CompanyEmbeddingService

class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            # Load model once at startup
            print("Loading sentence-transformers model...")
            cls._model = SentenceTransformer("all-MiniLM-L6-v2")
            print("Model loaded successfully.")
        return cls._instance

    def generate_embedding(self, text: str):
        if self._model is None:
            raise RuntimeError("Embedding model is not loaded")
        return self._model.encode([text])[0]

    def generate_icp_embedding(self, icp: ICP):
        text = ICPEmbeddingService.icp_to_text(icp)
        return self.generate_embedding(text)

    def generate_company_embedding(self, company: Company):
        text = CompanyEmbeddingService.company_to_text(company)
        return self.generate_embedding(text)
