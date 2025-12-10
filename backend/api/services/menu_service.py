"""
Menu Item Forecast Service - Business Logic
"""

import pandas as pd
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path
import logging

from backend.ml.models.menu_forecaster import MenuItemForecaster
from backend.api.schemas.menu_schemas import (
    MenuForecastResponse,
    ItemPrediction,
    CategoryTotal,
    TrendingItem
)

logger = logging.getLogger(__name__)


class MenuForecastService:
    """Service for generating menu item forecasts."""
    
    _models: Dict[str, MenuItemForecaster] = {}  # Model cache
    
    @staticmethod
    def get_model(outlet_code: str) -> MenuItemForecaster:
        """
        Load menu forecast model for an outlet.
        Uses caching to avoid reloading models.
        """
        
        # Check cache
        if outlet_code in MenuForecastService._models:
            return MenuForecastService._models[outlet_code]
        
        # Load from disk (use absolute path)
        project_root = Path(__file__).parent.parent.parent.parent
        model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_menu.pkl'
        
        if not model_path.exists():
            raise FileNotFoundError(
                f"Menu forecast model not found for outlet {outlet_code}. "
                f"Please train the model first. Expected path: {model_path}"
            )
        
        forecaster = MenuItemForecaster(outlet_code)
        forecaster.load_models(str(model_path.absolute()))
        
        # Cache it
        MenuForecastService._models[outlet_code] = forecaster
        
        logger.info(f"Loaded menu forecast model for {outlet_code}")
        
        return forecaster
    
    @staticmethod
    def generate_menu_forecast(
        outlet_code: str,
        forecast_days: int,
        item_ids: Optional[List[str]] = None,
        include_category_totals: bool = True,
        include_trends: bool = True
    ) -> MenuForecastResponse:
        """
        Generate menu item forecast for an outlet.
        
        Args:
            outlet_code: Outlet code (e.g., "PP001")
            forecast_days: Number of days to forecast
            item_ids: Optional list of specific items to forecast
            include_category_totals: Include category aggregations
            include_trends: Include trending items analysis
        
        Returns:
            MenuForecastResponse with predictions
        """
        
        # Load model
        forecaster = MenuForecastService.get_model(outlet_code)
        
        # Generate predictions
        predictions_df = forecaster.predict_all_items(periods=forecast_days)
        
        if len(predictions_df) == 0:
            raise ValueError(f"No predictions generated. Ensure models are trained for outlet {outlet_code}")
        
        # Filter to specific items if requested
        if item_ids is not None:
            predictions_df = predictions_df[predictions_df['item_id'].isin(item_ids)]
        
        # Convert to API format
        item_predictions = []
        for _, row in predictions_df.iterrows():
            prediction = ItemPrediction(
                date=pd.to_datetime(row['ds']).date(),
                item_id=row['item_id'],
                item_name=row['item_name'],
                category=row['category'],
                predicted_quantity=int(row['predicted_quantity']),
                lower_bound=int(row['yhat_lower']) if pd.notna(row.get('yhat_lower')) else None,
                upper_bound=int(row['yhat_upper']) if pd.notna(row.get('yhat_upper')) else None
            )
            item_predictions.append(prediction)
        
        # Calculate category totals
        category_totals = None
        if include_category_totals:
            cat_totals_df = forecaster.predict_category_totals(predictions_df)
            total_qty = predictions_df['predicted_quantity'].sum()
            
            category_totals = []
            for _, row in cat_totals_df.iterrows():
                cat_total = predictions_df[predictions_df['category'] == row['category']]['predicted_quantity'].sum()
                percentage = (cat_total / total_qty * 100) if total_qty > 0 else 0
                
                category_totals.append(CategoryTotal(
                    category=row['category'],
                    total_quantity=int(cat_total),
                    percentage_of_total=round(percentage, 2)
                ))
        
        # Identify trending items
        trending_items = None
        if include_trends:
            trends = forecaster.identify_trending_items(predictions_df)
            trending_items = trends
        
        # Generate recommendations
        recommendations = MenuForecastService._generate_recommendations(
            predictions_df,
            category_totals,
            trending_items
        )
        
        # Get insights for city
        insights = forecaster.generate_menu_insights(predictions_df)
        
        # Build response
        response = MenuForecastResponse(
            outlet_code=outlet_code,
            outlet_city=insights['city'],
            forecast_days=forecast_days,
            forecast_generated_at=datetime.now(),
            item_predictions=item_predictions,
            category_totals=category_totals,
            trending_items=trending_items,
            total_predicted_quantity=int(predictions_df['predicted_quantity'].sum()),
            items_forecasted=predictions_df['item_id'].nunique(),
            recommendations=recommendations
        )
        
        return response
    
    @staticmethod
    def _generate_recommendations(
        predictions_df: pd.DataFrame,
        category_totals: Optional[List[CategoryTotal]],
        trending_items: Optional[Dict]
    ) -> List[str]:
        """Generate actionable recommendations."""
        
        recommendations = []
        
        # Top items
        top_items = predictions_df.groupby(['item_name', 'category'])['predicted_quantity'].sum() \
                                  .sort_values(ascending=False).head(3)
        
        for (item_name, category), qty in top_items.items():
            recommendations.append(
                f"🔥 Top performer: {item_name} ({int(qty)} units total). Ensure adequate inventory."
            )
        
        # Trending items
        if trending_items:
            if trending_items.get('trending_up'):
                top_trending = list(trending_items['trending_up'].items())[:2]
                for item_name, pct in top_trending:
                    recommendations.append(
                        f"📈 Trending up: {item_name} (+{pct}%). Consider promotion."
                    )
            
            if trending_items.get('trending_down'):
                declining = list(trending_items['trending_down'].items())[:2]
                for item_name, pct in declining:
                    recommendations.append(
                        f"📉 Slow mover: {item_name} ({pct}% decline). Reduce orders or run discount."
                    )
        
        # Category balance
        if category_totals:
            top_category = max(category_totals, key=lambda x: x.percentage_of_total)
            if top_category.percentage_of_total > 40:
                recommendations.append(
                    f"🎯 Category balance: {top_category.category} dominates ({top_category.percentage_of_total}%). "
                    f"Consider promoting other categories."
                )
        
        return recommendations
    
    @staticmethod
    def get_top_items(outlet_code: str, limit: int = 10) -> List[Dict]:
        """Get top items by predicted quantity for next day."""
        
        forecaster = MenuForecastService.get_model(outlet_code)
        predictions = forecaster.predict_all_items(periods=1)
        
        if len(predictions) == 0:
            return []
        
        # Get tomorrow's predictions
        tomorrow = (datetime.now() + pd.Timedelta(days=1)).date()
        tomorrow_predictions = predictions[pd.to_datetime(predictions['ds']).dt.date == tomorrow]
        
        # Sort by quantity
        top_items = tomorrow_predictions.nlargest(limit, 'predicted_quantity')
        
        return top_items[['item_name', 'category', 'predicted_quantity']].to_dict('records')
    
    @staticmethod
    def get_category_totals(outlet_code: str, forecast_days: int = 7) -> List[CategoryTotal]:
        """Get category-level totals."""
        
        forecaster = MenuForecastService.get_model(outlet_code)
        predictions = forecaster.predict_all_items(periods=forecast_days)
        
        if len(predictions) == 0:
            return []
        
        cat_totals_df = forecaster.predict_category_totals(predictions)
        total_qty = predictions['predicted_quantity'].sum()
        
        category_totals = []
        for _, row in cat_totals_df.iterrows():
            cat_total = predictions[predictions['category'] == row['category']]['predicted_quantity'].sum()
            percentage = (cat_total / total_qty * 100) if total_qty > 0 else 0
            
            category_totals.append(CategoryTotal(
                category=row['category'],
                total_quantity=int(cat_total),
                percentage_of_total=round(percentage, 2)
            ))
        
        return category_totals
