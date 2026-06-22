from fastapi import APIRouter, HTTPException, Depends
from app.schemas.request import ProductDescriptionRequest
from app.schemas.product_analysis import ProductAnalysis
from app.schemas.icp import ICP
from app.services.product_analyzer import ProductAnalyzer
from app.services.icp_generator import ICPGenerator

router = APIRouter()

# Dependency injection for the services
def get_product_analyzer() -> ProductAnalyzer:
    return ProductAnalyzer()

def get_icp_generator() -> ICPGenerator:
    return ICPGenerator()

@router.post("/analyze-product", response_model=ProductAnalysis)
async def analyze_product(
    request: ProductDescriptionRequest,
    analyzer: ProductAnalyzer = Depends(get_product_analyzer)
):
    try:
        result = await analyzer.analyze(request.product_description)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="An unexpected error occurred.")

@router.post("/generate-icp", response_model=ICP)
async def generate_icp(
    request: ProductAnalysis,
    generator: ICPGenerator = Depends(get_icp_generator)
):
    try:
        result = await generator.generate(request)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="An unexpected error occurred.")
