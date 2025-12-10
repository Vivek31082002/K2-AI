"""
Hourly Forecast API Schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime
from backend.api.schemas.forecast_schemas import OutletCode


class HourlyForecastRequest(BaseModel):
    """Request for hourly forecast."""
    
    outlet_code: OutletCode = Field(..., example="PP001")
    forecast_date: date = Field(..., example="2024-12-15")
    hours: Optional[List[int]] = Field(None, description="Specific hours to forecast (0-23). If None, all operating hours.")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "forecast_date": "2024-12-15",
                "hours": None
            }
        }
    }


class HourlyPrediction(BaseModel):
    """Single hour prediction."""
    
    hour: int = Field(..., ge=0, le=23)
    hour_label: str
    predicted_revenue: float = Field(..., ge=0)
    lower_bound: Optional[float] = Field(None, ge=0)
    upper_bound: Optional[float] = Field(None, ge=0)
    is_peak_hour: bool
    expected_orders: Optional[int] = Field(None, ge=0)
    expected_customers: Optional[int] = Field(None, ge=0)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "hour": 12,
                "hour_label": "12 PM",
                "predicted_revenue": 45200.0,
                "lower_bound": 42100.0,
                "upper_bound": 48300.0,
                "is_peak_hour": True,
                "expected_orders": 100,
                "expected_customers": 130
            }
        }
    }


class HourlyForecastSummary(BaseModel):
    """Summary statistics for hourly forecast."""
    
    total_day_revenue: float = Field(..., ge=0)
    peak_hour: int = Field(..., ge=0, le=23)
    peak_hour_label: str
    peak_revenue: float = Field(..., ge=0)
    lowest_hour: int = Field(..., ge=0, le=23)
    lowest_revenue: float = Field(..., ge=0)
    lunch_period_revenue: float = Field(..., ge=0)
    dinner_period_revenue: float = Field(..., ge=0)
    total_expected_orders: int = Field(..., ge=0)
    total_expected_customers: int = Field(..., ge=0)


class HourlyForecastResponse(BaseModel):
    """Complete hourly forecast response."""
    
    outlet_code: str
    outlet_city: str
    forecast_date: date
    forecast_generated_at: datetime
    hourly_predictions: List[HourlyPrediction]
    summary: HourlyForecastSummary
    recommendations: List[str]
    model_accuracy: dict
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "outlet_city": "Mumbai",
                "forecast_date": "2024-12-15",
                "forecast_generated_at": "2024-12-08T12:00:00",
                "hourly_predictions": [],
                "summary": {
                    "total_day_revenue": 550000.0,
                    "peak_hour": 19,
                    "peak_hour_label": "07 PM",
                    "peak_revenue": 52000.0,
                    "lowest_hour": 10,
                    "lowest_revenue": 18500.0,
                    "lunch_period_revenue": 128000.0,
                    "dinner_period_revenue": 145000.0,
                    "total_expected_orders": 1222,
                    "total_expected_customers": 1589
                },
                "recommendations": [
                    "🔥 Peak hour: 07 PM with ₹52,000 expected..."
                ],
                "model_accuracy": {
                    "mape": 12.5,
                    "rmse": 5200.0
                }
            }
        }
    }
