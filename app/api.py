"""API routes for job fit explanation."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.schemas import ExplainFitRequest, ExplainFitResponse
from app.llm_client import generate_explanation

router = APIRouter(prefix="/v1")


@router.post("/explain-fit", response_model=ExplainFitResponse)
async def explain_fit(request: ExplainFitRequest) -> ExplainFitResponse:
    """Generate job fit explanation.
    
    Args:
        request: ExplainFitRequest with user_text, job_text, and language
    
    Returns:
        ExplainFitResponse with detailed fit analysis
    
    Raises:
        HTTPException: If request validation fails
    """
    try:
        # Validate inputs
        if not request.user_text.strip():
            raise HTTPException(status_code=400, detail="user_text cannot be empty")
        
        if not request.job_text.strip():
            raise HTTPException(status_code=400, detail="job_text cannot be empty")
        
        # Generate explanation
        response = await generate_explanation(
            user_text=request.user_text,
            job_text=request.job_text,
            language=request.language
        )
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        # Log unexpected errors
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Unexpected error in explain_fit: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

