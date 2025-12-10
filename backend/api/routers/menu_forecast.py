"""
Menu Item Forecast API Endpoints
"""

from fastapi import APIRouter, HTTPException, Request
from backend.api.schemas.menu_schemas import (
    MenuForecastRequest,
    MenuForecastResponse,
    OutletCode
)
from backend.api.services.menu_service import MenuForecastService
from backend.api.middleware.rate_limiting import limiter
import logging

router = APIRouter(prefix="/forecast/menu", tags=["Menu Item Forecasting"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=MenuForecastResponse)
@limiter.limit("100/60seconds")
async def generate_menu_forecast(request: Request, forecast_request: MenuForecastRequest):
    """
    Generate menu item-level demand forecast.
    
    **Example Request:**
    ```json
    {
        "outlet_code": "PP001",
        "forecast_days": 7,
        "item_ids": null,
        "include_category_totals": true,
        "include_trends": true
    }
    ```
    
    **Returns:**
    - Item-level demand predictions
    - Category summaries (optional)
    - Trending items analysis (optional)
    - Actionable recommendations
    """
    
    try:
        logger.info(f"Generating menu forecast for {forecast_request.outlet_code}, {forecast_request.forecast_days} days")
        
        forecast = MenuForecastService.generate_menu_forecast(
            outlet_code=forecast_request.outlet_code.value,
            forecast_days=forecast_request.forecast_days,
            item_ids=forecast_request.item_ids,
            include_category_totals=forecast_request.include_category_totals,
            include_trends=forecast_request.include_trends
        )
        
        logger.info(f"Menu forecast generated: {forecast.items_forecasted} items, {forecast.total_predicted_quantity} total units")
        
        return forecast
        
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=404,
            detail=f"Menu forecast model not found for outlet {forecast_request.outlet_code}. Please train the model first."
        )
    
    except Exception as e:
        logger.error(f"Menu forecast generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Menu forecast generation failed: {str(e)}"
        )


@router.get("/{outlet_code}/top-items")
@limiter.limit("100/60seconds")
async def get_top_items(request: Request, outlet_code: str, limit: int = 10):
    """
    Get top items by predicted quantity for tomorrow.
    
    **Example:** `/forecast/menu/PP001/top-items?limit=10`
    
    **Returns:**
    - Top N items with predicted quantities
    - Quick endpoint for dashboards
    """
    
    try:
        # Validate outlet code
        outlet_enum = OutletCode(outlet_code.upper())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid outlet code: {outlet_code}. Valid codes: {[e.value for e in OutletCode]}"
        )
    
    try:
        top_items = MenuForecastService.get_top_items(outlet_code, limit=limit)
        
        return {
            "outlet_code": outlet_code,
            "limit": limit,
            "top_items": top_items
        }
        
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=f"Menu forecast model not found for outlet {outlet_code}. Please train the model first."
        )
    except Exception as e:
        logger.error(f"Failed to get top items: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get top items: {str(e)}"
        )


@router.get("/{outlet_code}/categories")
@limiter.limit("100/60seconds")
async def get_category_totals(request: Request, outlet_code: str, days: int = 7):
    """
    Get category-level forecast totals.
    
    **Example:** `/forecast/menu/PP001/categories?days=7`
    
    **Returns:**
    - Category totals with percentages
    - Useful for high-level planning
    """
    
    try:
        # Validate outlet code
        outlet_enum = OutletCode(outlet_code.upper())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid outlet code: {outlet_code}. Valid codes: {[e.value for e in OutletCode]}"
        )
    
    try:
        category_totals = MenuForecastService.get_category_totals(outlet_code, forecast_days=days)
        
        return {
            "outlet_code": outlet_code,
            "forecast_days": days,
            "category_totals": [cat.dict() for cat in category_totals]
        }
        
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=f"Menu forecast model not found for outlet {outlet_code}. Please train the model first."
        )
    except Exception as e:
        logger.error(f"Failed to get category totals: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get category totals: {str(e)}"
        )
