"""
Forecast Endpoints
"""

from fastapi import APIRouter, HTTPException, Request
from backend.api.schemas.forecast_schemas import ForecastRequest, ForecastResponse, OutletCode
from backend.api.services.forecast_service import ForecastService
from backend.api.middleware.rate_limiting import limiter
import logging


router = APIRouter(prefix="/forecast", tags=["Forecasting"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=ForecastResponse)
@limiter.limit("100/60seconds")
async def generate_forecast(request: Request, forecast_request: ForecastRequest):
    """
    Generate revenue forecast for an outlet.
    
    **Example Request:**
    ```json
    {
        "outlet_code": "PP001",
        "forecast_days": 7,
        "include_confidence": true
    }
    ```
    
    **Returns:**
    - Daily revenue predictions
    - Confidence intervals (if requested)
    - Summary statistics
    - Model accuracy (MAPE)
    """
    
    try:
        logger.info(f"Generating forecast for {forecast_request.outlet_code}, {forecast_request.forecast_days} days")
        
        forecast = ForecastService.generate_forecast(
            outlet_code=forecast_request.outlet_code.value,
            forecast_days=forecast_request.forecast_days,
            include_confidence=forecast_request.include_confidence
        )
        
        logger.info(f"Forecast generated successfully for {forecast_request.outlet_code}")
        
        return forecast
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=404,
            detail=f"Model not found for outlet {forecast_request.outlet_code}"
        )
    
    except Exception as e:
        logger.error(f"Forecast generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Forecast generation failed: {str(e)}"
        )


@router.get("/{outlet_code}", response_model=ForecastResponse)
@limiter.limit("100/60seconds")
async def quick_forecast(request: Request, outlet_code: str, days: int = 7):
    """
    Quick forecast endpoint (GET request for convenience).
    
    **Example:** `/forecast/PP001?days=7`
    """
    
    try:
        # Validate outlet code
        outlet_enum = OutletCode(outlet_code.upper())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid outlet code: {outlet_code}. Valid codes: {[e.value for e in OutletCode]}"
        )
    
    forecast_request = ForecastRequest(
        outlet_code=outlet_enum,
        forecast_days=days,
        include_confidence=True
    )
    
    return await generate_forecast(request, forecast_request)
