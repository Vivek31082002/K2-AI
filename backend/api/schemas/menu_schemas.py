"""
Menu Item Forecast API Schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import date, datetime
from backend.api.schemas.forecast_schemas import OutletCode


class MenuForecastRequest(BaseModel):
    """Request for menu item forecast."""
    
    outlet_code: OutletCode = Field(..., example="PP001")
    forecast_days: int = Field(default=7, ge=1, le=30, example=7)
    item_ids: Optional[List[str]] = Field(None, description="Specific items to forecast. If None, forecast all trained items.")
    include_category_totals: bool = Field(True, description="Include category-level aggregations")
    include_trends: bool = Field(True, description="Include trending items analysis")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "forecast_days": 7,
                "item_ids": None,
                "include_category_totals": True,
                "include_trends": True
            }
        }
    }


class ItemPrediction(BaseModel):
    """Single item prediction for a specific date."""
    
    date: date
    item_id: str
    item_name: str
    category: str
    predicted_quantity: int = Field(..., ge=0)
    lower_bound: Optional[int] = Field(None, ge=0)
    upper_bound: Optional[int] = Field(None, ge=0)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "date": "2024-12-15",
                "item_id": "PIZZA_MARG",
                "item_name": "Margherita Pizza",
                "category": "Pizza",
                "predicted_quantity": 52,
                "lower_bound": 48,
                "upper_bound": 56
            }
        }
    }


class CategoryTotal(BaseModel):
    """Category-level total prediction."""
    
    category: str
    total_quantity: int = Field(..., ge=0)
    percentage_of_total: float = Field(..., ge=0, le=100)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "category": "Pizza",
                "total_quantity": 315,
                "percentage_of_total": 42.5
            }
        }
    }


class TrendingItem(BaseModel):
    """Trending item information."""
    
    item_name: str
    category: str
    trend_direction: str = Field(..., description="'up', 'down', or 'stable'")
    trend_percentage: float
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "item_name": "Paneer Tikka Pizza",
                "category": "Pizza",
                "trend_direction": "up",
                "trend_percentage": 12.5
            }
        }
    }


class MenuForecastResponse(BaseModel):
    """Complete menu item forecast response."""
    
    outlet_code: str
    outlet_city: str
    forecast_days: int
    forecast_generated_at: datetime
    item_predictions: List[ItemPrediction]
    category_totals: Optional[List[CategoryTotal]] = None
    trending_items: Optional[Dict] = None
    total_predicted_quantity: int = Field(..., ge=0)
    items_forecasted: int = Field(..., ge=0)
    recommendations: List[str]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "outlet_city": "Mumbai",
                "forecast_days": 7,
                "forecast_generated_at": "2024-12-08T12:00:00",
                "item_predictions": [],
                "category_totals": [],
                "trending_items": {},
                "total_predicted_quantity": 742,
                "items_forecasted": 15,
                "recommendations": []
            }
        }
    }
