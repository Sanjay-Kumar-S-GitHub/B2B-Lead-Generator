from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app = FastAPI(
    title="Product Analysis Service",
    description="Transforms an unstructured B2B product description into a structured Product Analysis JSON",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.company_routes import router as company_router
from app.api.lead_scoring_routes import router as lead_scoring_router

app.include_router(router)
app.include_router(company_router)
app.include_router(lead_scoring_router)

@app.get("/")
async def root():
    return {"message": "Welcome to the Product Analysis Service API."}
