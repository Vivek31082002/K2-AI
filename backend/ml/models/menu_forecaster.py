"""
Menu Item Forecasting Model

Predicts demand for individual menu items (SKU-level forecasting).

Business Use Cases:
- Individual item inventory management
- Menu engineering and optimization
- Identify trending items
- Prevent stockouts of popular items
- Reduce waste on slow-moving items

Author: K2 AI Team
Date: December 2024
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pickle
from pathlib import Path
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MenuItemForecaster:
    """
    Forecasts demand for individual menu items.
    
    Features:
    - Item-specific historical patterns
    - Category seasonality (Pizza, Burger, Beverage, etc.)
    - Day of week patterns per item
    - Cross-item correlations
    - Trending item detection
    """
    
    def __init__(self, outlet_code: str):
        self.outlet_code = outlet_code
        self.models = {}  # One model per item/category
        self.item_catalog = None
        self.metrics = {}
        
        # Outlet city mapping
        self.outlet_cities = {
            'PP001': 'Mumbai',
            'PP002': 'Mumbai',
            'PP003': 'Delhi',
            'PP004': 'Bangalore',
            'PP005': 'Pune'
        }
        
        logger.info(f"Initialized MenuItemForecaster for {outlet_code}")
    
    def get_menu_catalog(self) -> pd.DataFrame:
        """
        Get menu catalog with items and categories.
        
        In production, this would come from menu_items table.
        For now, returns standard QSR menu.
        """
        
        if self.item_catalog is not None:
            return self.item_catalog
        
        # Standard QSR menu catalog
        items = [
            # Pizzas
            {'item_id': 'PIZZA_MARG', 'item_name': 'Margherita Pizza', 'category': 'Pizza', 'price': 299, 'popularity': 'high'},
            {'item_id': 'PIZZA_PEPP', 'item_name': 'Pepperoni Pizza', 'category': 'Pizza', 'price': 349, 'popularity': 'high'},
            {'item_id': 'PIZZA_VEG', 'item_name': 'Veggie Supreme Pizza', 'category': 'Pizza', 'price': 329, 'popularity': 'medium'},
            {'item_id': 'PIZZA_PANEER', 'item_name': 'Paneer Tikka Pizza', 'category': 'Pizza', 'price': 339, 'popularity': 'high'},
            {'item_id': 'PIZZA_MEXICAN', 'item_name': 'Mexican Fiesta Pizza', 'category': 'Pizza', 'price': 359, 'popularity': 'medium'},
            
            # Burgers
            {'item_id': 'BURGER_VEG', 'item_name': 'Veg Burger', 'category': 'Burger', 'price': 149, 'popularity': 'high'},
            {'item_id': 'BURGER_CHICKEN', 'item_name': 'Chicken Burger', 'category': 'Burger', 'price': 179, 'popularity': 'high'},
            {'item_id': 'BURGER_CHEESE', 'item_name': 'Cheese Burger', 'category': 'Burger', 'price': 169, 'popularity': 'medium'},
            {'item_id': 'BURGER_SPICY', 'item_name': 'Spicy Paneer Burger', 'category': 'Burger', 'price': 159, 'popularity': 'medium'},
            
            # Beverages
            {'item_id': 'COKE', 'item_name': 'Coca Cola', 'category': 'Beverage', 'price': 60, 'popularity': 'high'},
            {'item_id': 'SPRITE', 'item_name': 'Sprite', 'category': 'Beverage', 'price': 60, 'popularity': 'high'},
            {'item_id': 'JUICE_ORANGE', 'item_name': 'Orange Juice', 'category': 'Beverage', 'price': 80, 'popularity': 'medium'},
            {'item_id': 'COFFEE', 'item_name': 'Coffee', 'category': 'Beverage', 'price': 70, 'popularity': 'medium'},
            {'item_id': 'MILKSHAKE', 'item_name': 'Chocolate Milkshake', 'category': 'Beverage', 'price': 120, 'popularity': 'medium'},
            
            # Sides
            {'item_id': 'FRIES', 'item_name': 'French Fries', 'category': 'Sides', 'price': 89, 'popularity': 'high'},
            {'item_id': 'WINGS', 'item_name': 'Chicken Wings', 'category': 'Sides', 'price': 199, 'popularity': 'medium'},
            {'item_id': 'GARLIC_BREAD', 'item_name': 'Garlic Bread', 'category': 'Sides', 'price': 99, 'popularity': 'high'},
            
            # Desserts
            {'item_id': 'BROWNIE', 'item_name': 'Chocolate Brownie', 'category': 'Dessert', 'price': 119, 'popularity': 'medium'},
            {'item_id': 'ICE_CREAM', 'item_name': 'Ice Cream Sundae', 'category': 'Dessert', 'price': 129, 'popularity': 'low'},
        ]
        
        self.item_catalog = pd.DataFrame(items)
        logger.info(f"Loaded {len(self.item_catalog)} menu items across {self.item_catalog['category'].nunique()} categories")
        
        return self.item_catalog
    
    def generate_sample_item_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Generate realistic sample menu item sales data.
        
        Patterns:
        - Popular items sell more
        - Pizza sales spike on weekends
        - Beverages steady throughout week
        - Burgers popular at lunch
        - Some items trending up/down over time
        """
        
        logger.info("Generating sample menu item data...")
        
        catalog = self.get_menu_catalog()
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Base daily quantities by popularity
        base_quantities = {
            'high': 45,      # Popular items: ~45/day
            'medium': 25,    # Medium items: ~25/day
            'low': 12        # Low items: ~12/day
        }
        
        # Category multipliers by day
        category_patterns = {
            'Pizza': {
                'weekend_boost': 1.6,
                'weekday_factor': 0.9
            },
            'Burger': {
                'weekend_boost': 1.2,
                'weekday_factor': 1.0
            },
            'Beverage': {
                'weekend_boost': 1.3,
                'weekday_factor': 1.0
            },
            'Sides': {
                'weekend_boost': 1.4,
                'weekday_factor': 0.95
            },
            'Dessert': {
                'weekend_boost': 1.5,
                'weekday_factor': 0.85
            }
        }
        
        data = []
        
        for date in dates:
            is_weekend = date.dayofweek in [5, 6]
            day_num = (date - dates[0]).days
            
            for _, item in catalog.iterrows():
                # Base quantity
                base_qty = base_quantities[item['popularity']]
                
                # Category pattern
                category = item['category']
                if is_weekend:
                    qty = base_qty * category_patterns[category]['weekend_boost']
                else:
                    qty = base_qty * category_patterns[category]['weekday_factor']
                
                # Add trend (some items growing, some declining)
                if item['item_id'] in ['PIZZA_PANEER', 'BURGER_CHICKEN', 'MILKSHAKE']:
                    # Trending up 15% over 6 months
                    trend = 1 + (0.15 * day_num / len(dates))
                    qty *= trend
                elif item['item_id'] in ['PIZZA_MEXICAN', 'ICE_CREAM']:
                    # Trending down 10%
                    trend = 1 - (0.10 * day_num / len(dates))
                    qty *= trend
                
                # Add randomness
                qty *= np.random.uniform(0.85, 1.15)
                qty = int(qty)
                
                # Revenue
                revenue = qty * item['price']
                
                data.append({
                    'date': date.date(),
                    'item_id': item['item_id'],
                    'item_name': item['item_name'],
                    'category': item['category'],
                    'quantity': qty,
                    'revenue': revenue,
                    'price': item['price'],
                    'is_weekend': is_weekend
                })
        
        df = pd.DataFrame(data)
        logger.info(f"Generated {len(df)} item-day records ({len(dates)} days × {len(catalog)} items)")
        
        return df
    
    def load_item_data(self, start_date: str, end_date: str, use_sample: bool = True) -> pd.DataFrame:
        """
        Load menu item sales data from database or generate sample.
        
        Returns:
            DataFrame with columns: date, item_id, item_name, category, quantity, revenue
        """
        
        if use_sample:
            return self.generate_sample_item_data(start_date, end_date)
        
        # Real database query (uncomment when you have real data)
        """
        from backend.ml.utils.db_connection import get_db_connection
        
        query = '''
        SELECT 
            DATE(oi.order_datetime) as date,
            oi.item_id,
            mi.item_name,
            mi.category,
            SUM(oi.quantity) as quantity,
            SUM(oi.quantity * oi.item_price) as revenue,
            mi.price
        FROM order_items oi
        JOIN menu_items mi ON oi.item_id = mi.item_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.outlet_code = %s
          AND DATE(oi.order_datetime) BETWEEN %s AND %s
        GROUP BY date, oi.item_id, mi.item_name, mi.category, mi.price
        ORDER BY date, oi.item_id
        '''
        
        conn = get_db_connection()
        df = pd.read_sql_query(query, conn, params=[self.outlet_code, start_date, end_date])
        conn.close()
        
        logger.info(f"Loaded {len(df)} item-day records from database")
        
        return df
        """
    
    def prepare_features(self, df: pd.DataFrame, item_id: str) -> pd.DataFrame:
        """
        Prepare features for a specific menu item.
        """
        
        # Filter to specific item
        item_df = df[df['item_id'] == item_id].copy()
        
        if len(item_df) == 0:
            logger.warning(f"No data for item {item_id}")
            return pd.DataFrame()
        
        # Prophet format
        item_df['ds'] = pd.to_datetime(item_df['date'])
        item_df['y'] = item_df['quantity']  # Predict quantity, not revenue
        
        # Temporal features
        item_df['day_of_week'] = item_df['ds'].dt.dayofweek
        item_df['is_weekend'] = item_df['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        item_df['month'] = item_df['ds'].dt.month
        
        # Sort and add lag features
        item_df = item_df.sort_values('ds').reset_index(drop=True)
        
        item_df['qty_lag_7'] = item_df['y'].shift(7)
        item_df['qty_lag_14'] = item_df['y'].shift(14)
        item_df['qty_rolling_7'] = item_df['y'].rolling(window=7, min_periods=1).mean()
        
        # Fill NaN
        item_df = item_df.fillna(item_df['y'].median())
        
        return item_df
    
    def train_item_model(self, df: pd.DataFrame, item_id: str) -> Optional[Prophet]:
        """
        Train Prophet model for a specific menu item.
        """
        
        item_df = self.prepare_features(df, item_id)
        
        if len(item_df) < 30:  # Need at least 30 days
            logger.warning(f"Insufficient data for {item_id}: {len(item_df)} days")
            return None
        
        # Initialize Prophet
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=False,
            interval_width=0.80,
            changepoint_prior_scale=0.05
        )
        
        # Add regressors
        for reg in ['is_weekend', 'qty_rolling_7']:
            if reg in item_df.columns:
                model.add_regressor(reg)
        
        # Train
        try:
            model.fit(item_df[['ds', 'y', 'is_weekend', 'qty_rolling_7']])
            return model
        except Exception as e:
            logger.error(f"Training failed for {item_id}: {e}")
            return None
    
    def train(self, df: pd.DataFrame, train_top_n: int = 15) -> Dict:
        """
        Train models for top N items by total quantity.
        
        Args:
            df: Item sales data
            train_top_n: Train models for top N items (default 15)
        
        Returns:
            Training metrics
        """
        
        logger.info(f"Training menu item forecasting models...")
        start_time = datetime.now()
        
        # Identify top items
        top_items = df.groupby('item_id').agg({
            'quantity': 'sum',
            'item_name': 'first',
            'category': 'first'
        }).sort_values('quantity', ascending=False).head(train_top_n)
        
        logger.info(f"Training models for top {len(top_items)} items")
        
        # Train model for each item
        trained_count = 0
        failed_items = []
        
        for item_id in top_items.index:
            item_name = top_items.loc[item_id, 'item_name']
            logger.info(f"  Training {item_id} ({item_name})...")
            
            model = self.train_item_model(df, item_id)
            
            if model is not None:
                self.models[item_id] = {
                    'model': model,
                    'item_name': item_name,
                    'category': top_items.loc[item_id, 'category'],
                    'total_qty': top_items.loc[item_id, 'quantity']
                }
                trained_count += 1
            else:
                failed_items.append(item_id)
        
        train_time = (datetime.now() - start_time).total_seconds()
        
        self.metrics = {
            'items_trained': trained_count,
            'items_failed': len(failed_items),
            'train_time': train_time,
            'failed_items': failed_items
        }
        
        logger.info(f"✓ Training complete in {train_time:.1f}s")
        logger.info(f"  Trained: {trained_count} items")
        logger.info(f"  Failed: {len(failed_items)} items")
        
        return self.metrics
    
    def predict_item(self, item_id: str, periods: int = 7) -> Optional[pd.DataFrame]:
        """
        Predict demand for a specific item.
        
        Args:
            item_id: Item identifier
            periods: Number of days to forecast
        
        Returns:
            DataFrame with predictions
        """
        
        if item_id not in self.models:
            logger.warning(f"No trained model for {item_id}")
            return None
        
        model_data = self.models[item_id]
        model = model_data['model']
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=periods)
        
        # Add regressors
        future['is_weekend'] = future['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        
        # For qty_rolling_7, use average from training
        # In production, would use actual recent quantities
        future['qty_rolling_7'] = model_data['total_qty'] / 184  # Average daily
        
        # Predict
        forecast = model.predict(future)
        
        # Get only future predictions
        forecast = forecast.tail(periods)
        
        # Add metadata
        forecast['item_id'] = item_id
        forecast['item_name'] = model_data['item_name']
        forecast['category'] = model_data['category']
        forecast['predicted_quantity'] = forecast['yhat'].round().astype(int)
        forecast['predicted_quantity'] = forecast['predicted_quantity'].clip(lower=0)  # No negative
        
        return forecast[['ds', 'item_id', 'item_name', 'category', 
                        'predicted_quantity', 'yhat_lower', 'yhat_upper']]
    
    def predict_all_items(self, periods: int = 7) -> pd.DataFrame:
        """
        Predict demand for all trained items.
        """
        
        all_predictions = []
        
        for item_id in self.models.keys():
            pred = self.predict_item(item_id, periods)
            if pred is not None:
                all_predictions.append(pred)
        
        if not all_predictions:
            return pd.DataFrame()
        
        return pd.concat(all_predictions, ignore_index=True)
    
    def predict_category_totals(self, predictions: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate item predictions to category level.
        """
        
        category_totals = predictions.groupby(['ds', 'category']).agg({
            'predicted_quantity': 'sum'
        }).reset_index()
        
        return category_totals
    
    def identify_trending_items(self, predictions: pd.DataFrame) -> Dict:
        """
        Identify trending items (growing vs declining demand).
        """
        
        # Compare first vs last day
        first_day = predictions.groupby('item_id')['predicted_quantity'].first()
        last_day = predictions.groupby('item_id')['predicted_quantity'].last()
        
        trend = ((last_day - first_day) / first_day * 100).round(1)
        
        trending_up = trend[trend > 5].sort_values(ascending=False).to_dict()
        trending_down = trend[trend < -5].sort_values().to_dict()
        
        # Get item names
        item_names = predictions.groupby('item_id')['item_name'].first().to_dict()
        
        return {
            'trending_up': {item_names.get(k, k): v for k, v in trending_up.items()},
            'trending_down': {item_names.get(k, k): v for k, v in trending_down.items()},
            'stable': len(trend) - len(trending_up) - len(trending_down)
        }
    
    def generate_menu_insights(self, predictions: pd.DataFrame) -> Dict:
        """
        Generate actionable menu insights.
        """
        
        # Top items by predicted quantity
        top_items = predictions.groupby(['item_name', 'category'])['predicted_quantity'].sum() \
                              .sort_values(ascending=False).head(5)
        
        # Category distribution
        category_mix = predictions.groupby('category')['predicted_quantity'].sum() \
                                 .sort_values(ascending=False)
        
        # Trending analysis
        trends = self.identify_trending_items(predictions)
        
        insights = {
            'outlet_code': self.outlet_code,
            'city': self.outlet_cities.get(self.outlet_code, 'Unknown'),
            'forecast_period': f"{predictions['ds'].min()} to {predictions['ds'].max()}",
            'top_items': top_items.to_dict(),
            'category_distribution': category_mix.to_dict(),
            'trending_items': trends,
            'total_predicted_quantity': int(predictions['predicted_quantity'].sum()),
            'items_forecasted': predictions['item_id'].nunique()
        }
        
        return insights
    
    def save_models(self, path: str):
        """Save all trained models."""
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'wb') as f:
            pickle.dump({
                'models': self.models,
                'item_catalog': self.item_catalog,
                'metrics': self.metrics,
                'outlet_code': self.outlet_code
            }, f)
        
        logger.info(f"✓ Saved {len(self.models)} models: {path}")
    
    def load_models(self, path: str):
        """Load trained models."""
        
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.models = data['models']
            self.item_catalog = data.get('item_catalog')
            self.metrics = data.get('metrics', {})
        
        logger.info(f"✓ Loaded {len(self.models)} models: {path}")
