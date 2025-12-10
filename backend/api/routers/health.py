"""
Health Check Endpoints
"""

from fastapi import APIRouter
from datetime import datetime
from backend.api.schemas.common import HealthResponse
from backend.api.config import settings
from backend.api.utils.model_loader import model_cache


router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/", response_model=HealthResponse)
async def health_check():
    """
    Basic health check endpoint.
    
    Returns service status and version.
    """
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        version=settings.APP_VERSION,
        models_loaded=len(model_cache.cache)
    )


@router.get("/ready")
async def readiness_check():
    """
    Readiness check - verifies models are loaded.
    """
    
    try:
        # Try loading one model
        model_cache.load_model("PP001")
        return {"status": "ready", "message": "Models accessible"}
    except Exception as e:
        return {"status": "not_ready", "error": str(e)}
