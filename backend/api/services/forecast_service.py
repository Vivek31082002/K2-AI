"""
Forecast Service - Business Logic
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List
from backend.api.utils.model_loader import model_cache
from backend.api.schemas.forecast_schemas import (
    ForecastResponse, DailyForecast, ForecastSummary
)


class ForecastService:
    """Service for generating forecasts."""
    
    @staticmethod
    def generate_forecast(
        outlet_code: str,
        forecast_days: int,
        include_confidence: bool
    ) -> ForecastResponse:
        """
        Generate forecast for an outlet.
        
        Args:
            outlet_code: Outlet ID
            forecast_days: Number of days to forecast
            include_confidence: Include confidence intervals
            
        Returns:
            ForecastResponse with predictions
        """
        
        # Load model
        forecaster = model_cache.load_model(outlet_code)
        
        # Generate predictions
        forecast_df = forecaster.predict(periods=forecast_days)
        
        # Convert to API format
        daily_forecasts = []
        
        for _, row in forecast_df.iterrows():
            daily = DailyForecast(
                date=pd.to_datetime(row['ds']).date(),
                day_name=row['day_name'],
                predicted_revenue=float(row['yhat']),
                lower_bound=float(row['yhat_lower']) if include_confidence else None,
                upper_bound=float(row['yhat_upper']) if include_confidence else None,
                is_weekend=bool(row['is_weekend'])
            )
            daily_forecasts.append(daily)
        
        # Calculate summary
        summary = ForecastService._calculate_summary(forecast_df)
        
        # Build response
        response = ForecastResponse(
            outlet_code=outlet_code,
            outlet_city=model_cache.get_city(outlet_code),
            forecast_generated_at=datetime.now(),
            forecast_days=forecast_days,
            daily_forecasts=daily_forecasts,
            summary=summary,
            model_mape=forecaster.metrics.get('test_mape', 0.0)
        )
        
        return response
    
    @staticmethod
    def _calculate_summary(forecast_df: pd.DataFrame) -> ForecastSummary:
        """Calculate summary statistics."""
        
        total = forecast_df['yhat'].sum()
        avg = forecast_df['yhat'].mean()
        
        # Weekend vs weekday
        weekend_mask = forecast_df['is_weekend'] == True
        weekday_mask = forecast_df['is_weekend'] == False
        
        weekend_avg = forecast_df[weekend_mask]['yhat'].mean() if weekend_mask.any() else 0.0
        weekday_avg = forecast_df[weekday_mask]['yhat'].mean() if weekday_mask.any() else avg
        
        # Handle NaN values
        if pd.isna(weekend_avg):
            weekend_avg = 0.0
        if pd.isna(weekday_avg):
            weekday_avg = avg
        
        # Weekend boost
        if weekday_avg > 0:
            boost = ((weekend_avg - weekday_avg) / weekday_avg) * 100
        else:
            boost = 0.0
        
        return ForecastSummary(
            total_revenue=float(total),
            average_daily=float(avg),
            weekend_average=float(weekend_avg),
            weekday_average=float(weekday_avg),
            weekend_boost_percent=float(boost)
        )
