"""
Channel Forecast API Schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import date, datetime
from enum import Enum
from backend.api.schemas.forecast_schemas import OutletCode


class ChannelType(str, Enum):
    """Sales channel types."""
    DINE_IN = "dine_in"
    DELIVERY = "delivery"
    TAKEAWAY = "takeaway"


class ChannelForecastRequest(BaseModel):
    """Request for channel forecast."""
    
    outlet_code: OutletCode = Field(..., example="PP001")
    forecast_days: int = Field(default=7, ge=1, le=30, description="Number of days to forecast")
    channels: Optional[List[ChannelType]] = Field(
        None, 
        description="Specific channels to forecast. If None, all channels are included."
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "forecast_days": 7,
                "channels": ["dine_in", "delivery"]
            }
        }
    }


class ChannelPrediction(BaseModel):
    """Single channel prediction for a date."""
    
    date: date
    channel: str = Field(..., description="Channel type: dine_in, delivery, or takeaway")
    predicted_revenue: float = Field(..., ge=0, description="Predicted revenue for this channel")
    predicted_orders: int = Field(..., ge=0, description="Predicted number of orders")
    percentage: float = Field(..., ge=0, le=100, description="Percentage of total daily revenue")
    lower_bound: Optional[float] = Field(None, ge=0, description="Lower confidence bound")
    upper_bound: Optional[float] = Field(None, ge=0, description="Upper confidence bound")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "date": "2024-12-15",
                "channel": "dine_in",
                "predicted_revenue": 202500.0,
                "predicted_orders": 389,
                "percentage": 45.0,
                "lower_bound": 185000.0,
                "upper_bound": 220000.0
            }
        }
    }


class ChannelTrend(BaseModel):
    """Channel trend analysis."""
    
    channel: str = Field(..., description="Channel type")
    trend_percentage: float = Field(..., description="Trend percentage (+5.2 means growing 5.2%)")
    direction: str = Field(..., description="Trend direction: growing, declining, or stable")
    avg_daily_revenue: float = Field(..., ge=0, description="Average daily revenue for this channel")
    avg_daily_orders: int = Field(..., ge=0, description="Average daily orders for this channel")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "channel": "delivery",
                "trend_percentage": 12.5,
                "direction": "growing",
                "avg_daily_revenue": 157500.0,
                "avg_daily_orders": 350
            }
        }
    }


class ChannelMix(BaseModel):
    """Channel mix distribution."""
    
    dine_in_percentage: float = Field(..., ge=0, le=100, description="Dine-in revenue percentage")
    delivery_percentage: float = Field(..., ge=0, le=100, description="Delivery revenue percentage")
    takeaway_percentage: float = Field(..., ge=0, le=100, description="Takeaway revenue percentage")
    dominant_channel: str = Field(..., description="Channel with highest revenue share")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "dine_in_percentage": 45.0,
                "delivery_percentage": 35.0,
                "takeaway_percentage": 20.0,
                "dominant_channel": "dine_in"
            }
        }
    }


class ChannelForecastResponse(BaseModel):
    """Complete channel forecast response."""
    
    outlet_code: str = Field(..., description="Outlet identifier")
    city: str = Field(..., description="Outlet city")
    forecast_days: int = Field(..., description="Number of days forecasted")
    generated_at: datetime = Field(..., description="Timestamp when forecast was generated")
    predictions: List[ChannelPrediction] = Field(..., description="Channel predictions by date")
    channel_mix: ChannelMix = Field(..., description="Overall channel mix distribution")
    trends: Dict[str, ChannelTrend] = Field(..., description="Trend analysis by channel")
    total_predicted_revenue: float = Field(..., ge=0, description="Total predicted revenue across all channels")
    recommendations: List[str] = Field(..., description="Actionable recommendations")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "outlet_code": "PP001",
                "city": "Mumbai",
                "forecast_days": 7,
                "generated_at": "2024-12-08T12:00:00",
                "predictions": [
                    {
                        "date": "2024-12-15",
                        "channel": "dine_in",
                        "predicted_revenue": 202500.0,
                        "predicted_orders": 389,
                        "percentage": 45.0
                    }
                ],
                "channel_mix": {
                    "dine_in_percentage": 45.0,
                    "delivery_percentage": 35.0,
                    "takeaway_percentage": 20.0,
                    "dominant_channel": "dine_in"
                },
                "trends": {
                    "delivery": {
                        "channel": "delivery",
                        "trend_percentage": 12.5,
                        "direction": "growing",
                        "avg_daily_revenue": 157500.0,
                        "avg_daily_orders": 350
                    }
                },
                "total_predicted_revenue": 3150000.0,
                "recommendations": [
                    "📊 Dine-In is dominant channel (45.0%). Optimize operations for this channel.",
                    "📈 Delivery growing at +12.5%. Invest in delivery infrastructure and marketing."
                ]
            }
        }
    }
