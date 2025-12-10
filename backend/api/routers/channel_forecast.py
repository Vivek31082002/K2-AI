"""
Channel Forecast API Endpoints
"""

from fastapi import APIRouter, HTTPException, Request, status
from typing import List
import logging

from backend.api.schemas.channel_schemas import (
    ChannelForecastRequest,
    ChannelForecastResponse,
    ChannelMix
)
from backend.api.schemas.forecast_schemas import OutletCode
from backend.api.services.channel_service import ChannelForecastService
from backend.api.middleware.rate_limiting import limiter

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/forecast/channel",
    tags=["Channel Forecasting"]
)


@router.post("/", response_model=ChannelForecastResponse)
@limiter.limit("100/60seconds")
async def generate_channel_forecast(request: Request, forecast_request: ChannelForecastRequest):
    """
    Generate channel-level sales forecast.
    
    Predicts revenue split across sales channels:
    - **Dine-in**: Customers eating in restaurant
    - **Delivery**: Online orders via Swiggy/Zomato/own app
    - **Takeaway**: Customer pickup
    
    **Example Request:**
    ```json
    {
        "outlet_code": "PP001",
        "forecast_days": 7,
        "channels": ["dine_in", "delivery"]
    }
    ```
    
    **Returns:**
    - Channel predictions by date
    - Channel mix distribution
    - Trend analysis (growing/declining/stable)
    - Actionable recommendations
    """
    try:
        logger.info(f"Channel forecast request: {forecast_request.outlet_code}, {forecast_request.forecast_days} days")
        
        channels = [ch.value for ch in forecast_request.channels] if forecast_request.channels else None
        
        response = ChannelForecastService.generate_channel_forecast(
            outlet_code=forecast_request.outlet_code.value,
            forecast_days=forecast_request.forecast_days,
            channels=channels
        )
        
        return response
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Channel forecast model not found. Please train the model first. {str(e)}"
        )
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating channel forecast: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate channel forecast: {str(e)}"
        )


@router.get("/{outlet_code}/mix", response_model=ChannelMix)
@limiter.limit("100/60seconds")
async def get_channel_mix(request: Request, outlet_code: OutletCode, days: int = 7):
    """
    Get quick channel mix summary.
    
    Returns percentage distribution across channels without full predictions.
    Useful for dashboards and quick insights.
    
    **Example:**
    ```
    GET /forecast/channel/PP001/mix?days=7
    ```
    
    **Returns:**
    - Channel mix percentages
    - Dominant channel identification
    """
    try:
        if days < 1 or days > 30:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="days must be between 1 and 30"
            )
        
        response = ChannelForecastService.generate_channel_forecast(
            outlet_code=outlet_code.value,
            forecast_days=days
        )
        
        return response.channel_mix
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Channel forecast model not found. Please train the model first."
        )
    except Exception as e:
        logger.error(f"Error getting channel mix: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{outlet_code}/trends")
@limiter.limit("100/60seconds")
async def get_channel_trends(request: Request, outlet_code: OutletCode, days: int = 7):
    """
    Get channel growth trends.
    
    Returns trend analysis (growing/declining/stable) for each channel.
    Useful for identifying which channels are growing or declining.
    
    **Example:**
    ```
    GET /forecast/channel/PP001/trends?days=7
    ```
    
    **Returns:**
    - Trend percentage for each channel
    - Direction (growing/declining/stable)
    - Average daily revenue and orders
    """
    try:
        if days < 1 or days > 30:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="days must be between 1 and 30"
            )
        
        response = ChannelForecastService.generate_channel_forecast(
            outlet_code=outlet_code.value,
            forecast_days=days
        )
        
        return {
            "outlet_code": outlet_code.value,
            "forecast_days": days,
            "trends": response.trends
        }
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Channel forecast model not found. Please train the model first."
        )
    except Exception as e:
        logger.error(f"Error getting trends: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
