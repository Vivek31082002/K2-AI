"""
Hourly Forecast Service - Business Logic
"""

import pandas as pd
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path
import pickle
import logging
import sys

from backend.ml.models.hourly_forecaster import HourlyForecaster
from backend.api.schemas.hourly_schemas import (
    HourlyForecastResponse,
    HourlyPrediction,
    HourlyForecastSummary
)

logger = logging.getLogger(__name__)


class HourlyForecastService:
    """Service for generating hourly forecasts."""
    
    _models: Dict[str, HourlyForecaster] = {}  # Model cache
    
    @staticmethod
    def get_model(outlet_code: str) -> HourlyForecaster:
        """
        Load hourly forecast model for an outlet.
        Uses caching to avoid reloading models.
        """
        
        # Check cache
        if outlet_code in HourlyForecastService._models:
            return HourlyForecastService._models[outlet_code]
        
        # Load from disk (use absolute path from project root)
        # Get project root (3 levels up from this file: backend/api/services -> backend -> project root)
        project_root = Path(__file__).parent.parent.parent.parent
        model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_hourly.pkl'
        
        if not model_path.exists():
            raise FileNotFoundError(
                f"Hourly forecast model not found for outlet {outlet_code}. "
                f"Please train the model first. Expected path: {model_path}"
            )
        
        forecaster = HourlyForecaster(outlet_code)
        forecaster.load_model(str(model_path.absolute()))
        
        # Cache it
        HourlyForecastService._models[outlet_code] = forecaster
        
        logger.info(f"Loaded hourly forecast model for {outlet_code}")
        
        return forecaster
    
    @staticmethod
    def generate_hourly_forecast(
        outlet_code: str,
        forecast_date: str,
        hours: Optional[List[int]] = None
    ) -> HourlyForecastResponse:
        """
        Generate hourly forecast for an outlet.
        
        Args:
            outlet_code: Outlet code (e.g., "PP001")
            forecast_date: Date to forecast (YYYY-MM-DD)
            hours: Optional list of specific hours to forecast
        
        Returns:
            HourlyForecastResponse with predictions
        """
        
        # Load model
        forecaster = HourlyForecastService.get_model(outlet_code)
        
        # Generate forecast
        insights = forecaster.predict_day_pattern(forecast_date)
        
        # Convert to API format
        hourly_predictions = []
        
        for hour_data in insights['hourly_forecast']:
            # Filter by hours if specified
            if hours is not None and hour_data['hour'] not in hours:
                continue
            
            prediction = HourlyPrediction(
                hour=int(hour_data['hour']),
                hour_label=hour_data['hour_label'],
                predicted_revenue=float(hour_data['yhat']),
                lower_bound=float(hour_data.get('yhat_lower', 0)) if hour_data.get('yhat_lower') is not None else None,
                upper_bound=float(hour_data.get('yhat_upper', 0)) if hour_data.get('yhat_upper') is not None else None,
                is_peak_hour=bool(hour_data.get('is_peak_hour', False)),
                expected_orders=int(hour_data.get('expected_orders', 0)) if hour_data.get('expected_orders') is not None else None,
                expected_customers=int(hour_data.get('expected_customers', 0)) if hour_data.get('expected_customers') is not None else None
            )
            hourly_predictions.append(prediction)
        
        # Build summary
        summary_data = insights['summary']
        summary = HourlyForecastSummary(
            total_day_revenue=float(summary_data['total_day_revenue']),
            peak_hour=int(summary_data['peak_hour']),
            peak_hour_label=summary_data['peak_hour_label'],
            peak_revenue=float(summary_data['peak_revenue']),
            lowest_hour=int(summary_data['lowest_hour']),
            lowest_revenue=float(summary_data['lowest_revenue']),
            lunch_period_revenue=float(summary_data['lunch_period_revenue']),
            dinner_period_revenue=float(summary_data['dinner_period_revenue']),
            total_expected_orders=int(summary_data['total_expected_orders']),
            total_expected_customers=int(summary_data['total_expected_customers'])
        )
        
        # Build response
        response = HourlyForecastResponse(
            outlet_code=insights['outlet_code'],
            outlet_city=insights['city'],
            forecast_date=pd.to_datetime(forecast_date).date(),
            forecast_generated_at=datetime.now(),
            hourly_predictions=hourly_predictions,
            summary=summary,
            recommendations=insights['recommendations'],
            model_accuracy=insights['model_accuracy']
        )
        
        return response
