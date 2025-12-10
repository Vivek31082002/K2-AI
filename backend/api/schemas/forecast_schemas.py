"""
Forecast API Schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime
from enum import Enum


class OutletCode(str, Enum):
    PP001 = "PP001"
    PP002 = "PP002"
    PP003 = "PP003"
    PP004 = "PP004"
    PP005 = "PP005"


class ForecastRequest(BaseModel):
    """Request for forecast."""

    outlet_code: OutletCode = Field(..., example="PP001")
    forecast_days: int = Field(default=7, ge=1, le=30)
    include_confidence: bool = True
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "forecast_days": 7,
                "include_confidence": True
            }
        }
    }


class DailyForecast(BaseModel):
    """Single day forecast."""

    date: date
    day_name: str
    predicted_revenue: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    is_weekend: bool
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "date": "2024-12-14",
                "day_name": "Saturday",
                "predicted_revenue": 554117.56,
                "lower_bound": 536789.34,
                "upper_bound": 571443.78,
                "is_weekend": True
            }
        }
    }


class ForecastSummary(BaseModel):
    """Summary statistics."""

    total_revenue: float
    average_daily: float
    weekend_average: float
    weekday_average: float
    weekend_boost_percent: float


class ForecastResponse(BaseModel):
    """Complete forecast response."""

    outlet_code: str
    outlet_city: str
    forecast_generated_at: datetime
    forecast_days: int
    daily_forecasts: List[DailyForecast]
    summary: ForecastSummary
    model_mape: float
    
    model_config = {
        "protected_namespaces": (),  # Allow fields starting with "model_"
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "outlet_city": "Mumbai",
                "forecast_generated_at": "2024-12-07T20:30:00",
                "forecast_days": 7,
                "daily_forecasts": [],
                "summary": {
                    "total_revenue": 2905887.0,
                    "average_daily": 415127.0,
                    "weekend_average": 547129.0,
                    "weekday_average": 362326.0,
                    "weekend_boost_percent": 51.0
                },
                "model_mape": 10.12
            }
        }
    }
