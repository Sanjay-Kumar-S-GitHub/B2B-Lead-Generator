from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.schemas.company import Company
from app.schemas.lead_score_request import SingleLeadScoreRequest, BatchLeadScoreRequest
from app.services.hybrid_pipeline import HybridPipelineService

router = APIRouter()

def get_pipeline_service() -> HybridPipelineService:
    return HybridPipelineService()

@router.post("/score-company", response_model=Company)
async def score_company(
    request: SingleLeadScoreRequest,
    pipeline: HybridPipelineService = Depends(get_pipeline_service)
):
    try:
        result = await pipeline.score_batch(request.icp, [request.company])
        return result[0] if result else request.company
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="An unexpected error occurred.")

@router.post("/score-companies", response_model=List[Company])
async def score_companies(
    request: BatchLeadScoreRequest,
    pipeline: HybridPipelineService = Depends(get_pipeline_service)
):
    try:
        result = await pipeline.score_batch(request.icp, request.companies)
        return result
    except ValueError as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
