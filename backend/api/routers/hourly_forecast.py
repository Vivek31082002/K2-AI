"""
Hourly Forecast API Endpoints
"""

from fastapi import APIRouter, HTTPException, Request
from backend.api.schemas.hourly_schemas import (
    HourlyForecastRequest,
    HourlyForecastResponse,
    OutletCode
)
from backend.api.services.hourly_service import HourlyForecastService
from backend.api.middleware.rate_limiting import limiter
import logging

router = APIRouter(prefix="/forecast/hourly", tags=["Hourly Forecasting"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=HourlyForecastResponse)
@limiter.limit("100/60seconds")
async def generate_hourly_forecast(request: Request, forecast_request: HourlyForecastRequest):
    """
    Generate hourly sales forecast for a specific date.
    
    **Example Request:**
    ```json
    {
        "outlet_code": "PP001",
        "forecast_date": "2024-12-15",
        "hours": null
    }
    ```
    
    **Returns:**
    - Hour-by-hour revenue predictions
    - Peak hour identification
    - Summary statistics
    - Actionable recommendations
    - Model accuracy metrics
    """
    
    try:
        logger.info(f"Generating hourly forecast for {forecast_request.outlet_code} on {forecast_request.forecast_date}")
        
        forecast = HourlyForecastService.generate_hourly_forecast(
            outlet_code=forecast_request.outlet_code.value,
            forecast_date=forecast_request.forecast_date.strftime('%Y-%m-%d'),
            hours=forecast_request.hours
        )
        
        logger.info(f"Hourly forecast generated successfully for {forecast_request.outlet_code}")
        
        return forecast
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=404,
            detail=f"Hourly forecast model not found for outlet {forecast_request.outlet_code}. Please train the model first."
        )
    
    except Exception as e:
        logger.error(f"Hourly forecast generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Hourly forecast generation failed: {str(e)}"
        )


@router.get("/{outlet_code}/{date}", response_model=HourlyForecastResponse)
@limiter.limit("100/60seconds")
async def quick_hourly_forecast(request: Request, outlet_code: str, date: str):
    """
    Quick hourly forecast endpoint (GET request for convenience).
    
    **Example:** `/forecast/hourly/PP001/2024-12-15`
    """
    
    try:
        # Validate outlet code
        outlet_enum = OutletCode(outlet_code.upper())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid outlet code: {outlet_code}. Valid codes: {[e.value for e in OutletCode]}"
        )
    
    forecast_request = HourlyForecastRequest(
        outlet_code=outlet_enum,
        forecast_date=date,
        hours=None
    )
    
    return await generate_hourly_forecast(request, forecast_request)
