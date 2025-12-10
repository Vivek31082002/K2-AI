"""
Channel Forecast Service - Business Logic
"""

from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import logging

from backend.ml.models.channel_forecaster import ChannelForecaster
from backend.api.schemas.channel_schemas import (
    ChannelForecastResponse,
    ChannelPrediction,
    ChannelTrend,
    ChannelMix
)

logger = logging.getLogger(__name__)


class ChannelForecastService:
    """Service for generating channel forecasts."""
    
    _models: Dict[str, ChannelForecaster] = {}  # Model cache
    
    @staticmethod
    def get_model(outlet_code: str) -> ChannelForecaster:
        """
        Load and cache channel forecaster model.
        
        Args:
            outlet_code: Outlet identifier
            
        Returns:
            ChannelForecaster instance
            
        Raises:
            FileNotFoundError: If model file doesn't exist
        """
        # Check cache
        if outlet_code in ChannelForecastService._models:
            return ChannelForecastService._models[outlet_code]
        
        # Load from disk
        project_root = Path(__file__).parent.parent.parent.parent
        model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_channel.pkl'
        
        if not model_path.exists():
            raise FileNotFoundError(
                f"Channel forecast model not found for outlet {outlet_code}. "
                f"Please train the model first. Expected path: {model_path}"
            )
        
        forecaster = ChannelForecaster(outlet_code)
        forecaster.load_models(str(model_path))
        
        # Cache the model
        ChannelForecastService._models[outlet_code] = forecaster
        
        logger.info(f"Loaded channel models for {outlet_code}")
        return forecaster
    
    @staticmethod
    def generate_channel_forecast(
        outlet_code: str,
        forecast_days: int = 7,
        channels: Optional[List[str]] = None
    ) -> ChannelForecastResponse:
        """
        Generate channel forecast for an outlet.
        
        Args:
            outlet_code: Outlet identifier
            forecast_days: Number of days to forecast
            channels: List of channels to forecast (None = all)
        
        Returns:
            ChannelForecastResponse with predictions and insights
        """
        logger.info(f"Generating channel forecast for {outlet_code}, {forecast_days} days")
        
        # Load model
        forecaster = ChannelForecastService.get_model(outlet_code)
        
        # Generate predictions
        predictions_df = forecaster.predict_all_channels(periods=forecast_days)
        predictions_df = forecaster.calculate_channel_mix(predictions_df)
        
        # Filter to requested channels if specified
        if channels:
            predictions_df = predictions_df[predictions_df['channel'].isin(channels)]
        
        # Convert to schema objects
        predictions = []
        for _, row in predictions_df.iterrows():
            pred = ChannelPrediction(
                date=row['ds'].date(),
                channel=row['channel'],
                predicted_revenue=float(row['predicted_revenue']),
                predicted_orders=int(row['predicted_orders']),
                percentage=float(row['percentage']),
                lower_bound=float(row.get('yhat_lower', 0)) if 'yhat_lower' in row else None,
                upper_bound=float(row.get('yhat_upper', 0)) if 'yhat_upper' in row else None
            )
            predictions.append(pred)
        
        # Analyze trends
        trends_data = forecaster.analyze_channel_trends(predictions_df)
        trends = {
            channel: ChannelTrend(
                channel=channel,
                trend_percentage=data['trend_percentage'],
                direction=data['direction'],
                avg_daily_revenue=data['avg_daily_revenue'],
                avg_daily_orders=data['avg_daily_orders']
            )
            for channel, data in trends_data.items()
        }
        
        # Calculate channel mix
        channel_totals = predictions_df.groupby('channel')['predicted_revenue'].sum()
        total = channel_totals.sum()
        channel_mix_pcts = (channel_totals / total * 100).round(1).to_dict()
        
        channel_mix = ChannelMix(
            dine_in_percentage=channel_mix_pcts.get('dine_in', 0.0),
            delivery_percentage=channel_mix_pcts.get('delivery', 0.0),
            takeaway_percentage=channel_mix_pcts.get('takeaway', 0.0),
            dominant_channel=channel_totals.idxmax()
        )
        
        # Generate insights and recommendations
        insights = forecaster.generate_insights(predictions_df, trends_data)
        recommendations = forecaster.generate_recommendations(insights)
        
        # Build response
        response = ChannelForecastResponse(
            outlet_code=outlet_code,
            city=insights['city'],
            forecast_days=forecast_days,
            generated_at=datetime.now(),
            predictions=predictions,
            channel_mix=channel_mix,
            trends=trends,
            total_predicted_revenue=float(total),
            recommendations=recommendations
        )
        
        logger.info(f"✓ Generated forecast: {len(predictions)} predictions")
        
        return response
