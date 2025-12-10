"""
Hourly Sales Forecasting Model

Predicts revenue for each hour of the day (0-23 hours).

Business Use Cases:
- Staff scheduling (more staff during peak hours)
- Kitchen prep timing
- Delivery partner allocation
- Real-time inventory decisions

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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HourlyForecaster:
    """
    Forecasts revenue at hourly granularity.
    
    Features:
    - Hour of day (0-23)
    - Day of week
    - Is weekend
    - Is holiday
    - Historical hourly patterns
    - Rolling averages by hour
    """
    
    def __init__(self, outlet_code: str):
        self.outlet_code = outlet_code
        self.model = None
        self.hourly_patterns = None  # Average revenue by hour
        self.metrics = {}
        
        # Hourly business rules
        self.operating_hours = {
            'open': 10,   # 10 AM
            'close': 23   # 11 PM
        }
        
        # Outlet city mapping
        self.outlet_cities = {
            'PP001': 'Mumbai',
            'PP002': 'Mumbai',
            'PP003': 'Delhi',
            'PP004': 'Bangalore',
            'PP005': 'Pune'
        }
        
        logger.info(f"Initialized HourlyForecaster for {outlet_code}")
    
    def generate_sample_hourly_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Generate realistic sample hourly data if database doesn't have it.
        
        Based on typical QSR patterns:
        - Peak hours: 12-1pm (lunch), 7-9pm (dinner)
        - Low hours: 10-11am, 3-5pm, 10-11pm
        - Weekend boost: 30-50% higher
        """
        
        logger.info("Generating sample hourly data (using realistic QSR patterns)")
        
        # Date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Hourly patterns (typical for QSR)
        hourly_base_revenue = {
            10: 15000,   # Opening - slow
            11: 25000,   # Pre-lunch pickup
            12: 45000,   # Lunch peak
            13: 42000,   # Lunch continues
            14: 28000,   # Post-lunch slow
            15: 18000,   # Afternoon lull
            16: 20000,   # Tea time
            17: 25000,   # Early dinner prep
            18: 35000,   # Dinner pickup
            19: 52000,   # Dinner peak
            20: 48000,   # Dinner continues
            21: 35000,   # Late dinner
            22: 22000,   # Winding down
            23: 12000    # Closing
        }
        
        data = []
        
        for date in dates:
            is_weekend = date.dayofweek in [5, 6]
            
            for hour in range(self.operating_hours['open'], self.operating_hours['close'] + 1):
                base_revenue = hourly_base_revenue[hour]
                
                # Weekend boost
                if is_weekend:
                    revenue = base_revenue * np.random.uniform(1.3, 1.5)
                else:
                    revenue = base_revenue * np.random.uniform(0.9, 1.1)
                
                # Add some randomness
                revenue *= np.random.uniform(0.95, 1.05)
                
                # Orders: revenue / avg_order_value
                avg_order_value = 450
                order_count = int(revenue / avg_order_value)
                
                # Customers (some orders have multiple people)
                customer_count = int(order_count * np.random.uniform(1.2, 1.5))
                
                data.append({
                    'date': date.date(),
                    'hour': hour,
                    'datetime': datetime.combine(date.date(), datetime.min.time()) + timedelta(hours=hour),
                    'revenue': revenue,
                    'order_count': order_count,
                    'customer_count': customer_count,
                    'is_weekend': is_weekend
                })
        
        df = pd.DataFrame(data)
        logger.info(f"Generated {len(df)} hourly records")
        
        return df
    
    def load_hourly_data(self, start_date: str, end_date: str, use_sample: bool = True) -> pd.DataFrame:
        """
        Load hourly sales data from database or generate sample data.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            use_sample: If True, generate sample data instead of querying DB
        
        Returns:
            DataFrame with hourly records
        """
        
        if use_sample:
            return self.generate_sample_hourly_data(start_date, end_date)
        
        # Real database query (uncomment when you have real data)
        """
        from backend.ml.utils.db_connection import get_db_connection
        
        query = '''
        SELECT 
            DATE(order_datetime) as date,
            EXTRACT(HOUR FROM order_datetime) as hour,
            SUM(total_amount) as revenue,
            COUNT(DISTINCT order_id) as order_count,
            COUNT(DISTINCT customer_id) as customer_count,
            EXTRACT(DOW FROM order_datetime) IN (0, 6) as is_weekend
        FROM orders
        WHERE outlet_code = %s
          AND order_datetime BETWEEN %s AND %s
          AND EXTRACT(HOUR FROM order_datetime) BETWEEN %s AND %s
        GROUP BY date, hour, is_weekend
        ORDER BY date, hour
        '''
        
        conn = get_db_connection()
        df = pd.read_sql_query(
            query, 
            conn, 
            params=[
                self.outlet_code, 
                start_date, 
                end_date,
                self.operating_hours['open'],
                self.operating_hours['close']
            ]
        )
        conn.close()
        
        # Create full datetime
        df['datetime'] = pd.to_datetime(df['date']) + pd.to_timedelta(df['hour'], unit='h')
        
        logger.info(f"Loaded {len(df)} hourly records from database")
        
        return df
        """
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineer features for hourly forecasting.
        """
        
        logger.info("Preparing hourly features...")
        
        # Ensure datetime column
        if 'datetime' not in df.columns:
            df['datetime'] = pd.to_datetime(df['date']) + pd.to_timedelta(df['hour'], unit='h')
        
        # Prophet format
        df['ds'] = df['datetime']
        df['y'] = df['revenue']
        
        # Temporal features
        df['hour'] = df['datetime'].dt.hour
        df['day_of_week'] = df['datetime'].dt.dayofweek
        df['is_weekend'] = df['datetime'].dt.dayofweek.isin([5, 6]).astype(int)
        
        # Peak period indicators
        df['is_lunch_hour'] = df['hour'].isin([11, 12, 13]).astype(int)
        df['is_dinner_hour'] = df['hour'].isin([19, 20, 21]).astype(int)
        df['is_peak_hour'] = ((df['hour'] >= 12) & (df['hour'] <= 13) | 
                              (df['hour'] >= 19) & (df['hour'] <= 21)).astype(int)
        
        # Sort by datetime
        df = df.sort_values('datetime').reset_index(drop=True)
        
        # Rolling averages by hour (same hour, different days)
        df['revenue_lag_24h'] = df.groupby('hour')['revenue'].shift(1)  # Yesterday same hour
        df['revenue_lag_168h'] = df.groupby('hour')['revenue'].shift(7)  # Last week same hour
        
        # Rolling average for same hour over last 7 days
        df['revenue_rolling_7d'] = df.groupby('hour')['revenue'].transform(
            lambda x: x.rolling(window=7, min_periods=1).mean()
        )
        
        # Fill NaN with median by hour
        for col in ['revenue_lag_24h', 'revenue_lag_168h', 'revenue_rolling_7d']:
            if col in df.columns:
                df[col] = df.groupby('hour')[col].transform(
                    lambda x: x.fillna(x.median())
                )
        
        logger.info(f"✓ Features prepared: {len(df.columns)} columns")
        
        return df
    
    def train(self, df: pd.DataFrame, test_size: int = 72) -> Dict:
        """
        Train Prophet model for hourly forecasting.
        
        Args:
            df: Training data
            test_size: Number of hours for test set (default: 72 = 3 days)
        
        Returns:
            Dict with training metrics
        """
        
        logger.info("Training hourly forecast model...")
        start_time = datetime.now()
        
        # Prepare features
        df = self.prepare_features(df)
        
        # Calculate hourly patterns (for baseline and future predictions)
        self.hourly_patterns = df.groupby('hour').agg({
            'revenue': ['mean', 'std', 'min', 'max'],
            'order_count': 'mean',
            'customer_count': 'mean'
        }).to_dict('index')
        
        # Split train/test
        train_df = df.iloc[:-test_size]
        test_df = df.iloc[-test_size:]
        
        logger.info(f"Train: {len(train_df)} hours, Test: {len(test_df)} hours")
        
        # Initialize Prophet with hourly configuration
        self.model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=False,
            interval_width=0.80,
            changepoint_prior_scale=0.05,
            seasonality_mode='multiplicative'
        )
        
        # Add custom hourly seasonality
        self.model.add_seasonality(
            name='hourly',
            period=1,
            fourier_order=8  # Capture intra-day patterns
        )
        
        # Add regressors
        regressors = ['is_weekend', 'is_lunch_hour', 'is_dinner_hour', 
                      'revenue_lag_24h', 'revenue_rolling_7d']
        
        for reg in regressors:
            if reg in train_df.columns:
                self.model.add_regressor(reg)
                logger.info(f"  Added regressor: {reg}")
        
        # Train
        self.model.fit(train_df[['ds', 'y'] + regressors])
        
        train_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"✓ Training complete in {train_time:.1f}s")
        
        # Validate on test set
        test_forecast = self.model.predict(test_df[['ds'] + regressors])
        
        # Calculate metrics
        from sklearn.metrics import mean_absolute_percentage_error, mean_squared_error, r2_score
        
        y_true = test_df['y'].values
        y_pred = test_forecast['yhat'].values
        
        mape = mean_absolute_percentage_error(y_true, y_pred) * 100
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        
        self.metrics = {
            'test_mape': mape,
            'test_rmse': rmse,
            'test_r2': r2,
            'train_time': train_time,
            'train_samples': len(train_df),
            'test_samples': len(test_df)
        }
        
        logger.info(f"✓ Validation MAPE: {mape:.2f}%")
        logger.info(f"✓ Validation RMSE: ₹{rmse:,.0f}")
        logger.info(f"✓ Validation R²: {r2:.3f}")
        
        return self.metrics
    
    def predict_hours(self, date: str, hours: List[int] = None) -> pd.DataFrame:
        """
        Predict revenue for specific hours on a given date.
        
        Args:
            date: Date in YYYY-MM-DD format
            hours: List of hours (0-23). If None, predict all operating hours.
        
        Returns:
            DataFrame with hourly predictions
        """
        
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        if hours is None:
            hours = list(range(self.operating_hours['open'], self.operating_hours['close'] + 1))
        
        # Create future dataframe
        target_date = pd.to_datetime(date)
        datetimes = [target_date + timedelta(hours=h) for h in hours]
        
        future = pd.DataFrame({'ds': datetimes})
        
        # Add features
        future['hour'] = future['ds'].dt.hour
        future['is_weekend'] = future['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        future['is_lunch_hour'] = future['hour'].isin([11, 12, 13]).astype(int)
        future['is_dinner_hour'] = future['hour'].isin([19, 20, 21]).astype(int)
        
        # For lag features, use historical hourly averages
        future['revenue_lag_24h'] = future['hour'].map(
            lambda h: self.hourly_patterns[h][('revenue', 'mean')] if h in self.hourly_patterns else 30000
        )
        
        future['revenue_rolling_7d'] = future['hour'].map(
            lambda h: self.hourly_patterns[h][('revenue', 'mean')] if h in self.hourly_patterns else 30000
        )
        
        # Predict
        forecast = self.model.predict(future)
        
        # Add metadata
        forecast['hour'] = forecast['ds'].dt.hour
        forecast['hour_label'] = forecast['ds'].dt.strftime('%I %p')  # "11 AM"
        forecast['day_name'] = forecast['ds'].dt.strftime('%A')
        forecast['is_peak_hour'] = forecast['hour'].isin([11, 12, 13, 19, 20, 21])
        
        # Estimate orders and customers
        avg_order_value = 450  # ₹450 average
        forecast['expected_orders'] = (forecast['yhat'] / avg_order_value).astype(int)
        forecast['expected_customers'] = (forecast['expected_orders'] * 1.3).astype(int)
        
        return forecast[['ds', 'hour', 'hour_label', 'day_name', 'yhat', 
                        'yhat_lower', 'yhat_upper', 'is_peak_hour',
                        'expected_orders', 'expected_customers']]
    
    def predict_day_pattern(self, date: str) -> Dict:
        """
        Predict entire day's hourly pattern and identify peaks.
        
        Returns rich insights dictionary.
        """
        
        forecast = self.predict_hours(date)
        
        # Calculate insights
        peak_hour = forecast.loc[forecast['yhat'].idxmax()]
        lowest_hour = forecast.loc[forecast['yhat'].idxmin()]
        
        lunch_hours = forecast[forecast['hour'].isin([11, 12, 13])]
        dinner_hours = forecast[forecast['hour'].isin([19, 20, 21])]
        
        insights = {
            'date': date,
            'outlet_code': self.outlet_code,
            'city': self.outlet_cities.get(self.outlet_code, 'Unknown'),
            'hourly_forecast': forecast.to_dict('records'),
            'summary': {
                'total_day_revenue': float(forecast['yhat'].sum()),
                'peak_hour': int(peak_hour['hour']),
                'peak_hour_label': peak_hour['hour_label'],
                'peak_revenue': float(peak_hour['yhat']),
                'lowest_hour': int(lowest_hour['hour']),
                'lowest_revenue': float(lowest_hour['yhat']),
                'lunch_period_revenue': float(lunch_hours['yhat'].sum()),
                'dinner_period_revenue': float(dinner_hours['yhat'].sum()),
                'total_expected_orders': int(forecast['expected_orders'].sum()),
                'total_expected_customers': int(forecast['expected_customers'].sum()),
            },
            'recommendations': self._generate_hourly_recommendations(forecast),
            'model_accuracy': {
                'mape': self.metrics.get('test_mape', 0),
                'rmse': self.metrics.get('test_rmse', 0)
            }
        }
        
        return insights
    
    def _generate_hourly_recommendations(self, forecast: pd.DataFrame) -> List[str]:
        """Generate actionable recommendations based on hourly forecast."""
        
        recommendations = []
        
        # Peak hour recommendation
        peak_hour = forecast.loc[forecast['yhat'].idxmax()]
        recommendations.append(
            f"🔥 Peak hour: {peak_hour['hour_label']} with ₹{peak_hour['yhat']:,.0f} expected. "
            f"Schedule maximum staff ({int(peak_hour['expected_customers'] / 15)} persons) "
            f"during {int(peak_hour['hour'])-1}:00-{int(peak_hour['hour'])+1}:00 window."
        )
        
        # Lunch vs dinner comparison
        lunch_revenue = forecast[forecast['hour'].isin([11, 12, 13])]['yhat'].sum()
        dinner_revenue = forecast[forecast['hour'].isin([19, 20, 21])]['yhat'].sum()
        
        if lunch_revenue > dinner_revenue * 1.2:
            recommendations.append(
                f"🍝 Lunch rush dominates: ₹{lunch_revenue:,.0f} (lunch) vs ₹{dinner_revenue:,.0f} (dinner). "
                f"Prioritize lunch prep and ensure adequate 11am-2pm staffing."
            )
        elif dinner_revenue > lunch_revenue * 1.2:
            recommendations.append(
                f"🍕 Dinner rush dominates: ₹{dinner_revenue:,.0f} (dinner) vs ₹{lunch_revenue:,.0f} (lunch). "
                f"Ensure adequate evening inventory and delivery capacity 7pm-10pm."
            )
        else:
            recommendations.append(
                f"⚖️ Balanced day: Lunch (₹{lunch_revenue:,.0f}) and dinner (₹{dinner_revenue:,.0f}) "
                f"are comparable. Maintain consistent staffing throughout."
            )
        
        # Slow hour recommendation
        slow_hours = forecast[forecast['yhat'] < forecast['yhat'].quantile(0.25)]
        if len(slow_hours) > 0:
            slow_hours_list = slow_hours['hour_label'].tolist()
            recommendations.append(
                f"⏰ Slow periods: {', '.join(slow_hours_list[:3])}. "
                f"Reduce staff, schedule breaks, or run promotions during these hours."
            )
        
        return recommendations
    
    def save_model(self, path: str):
        """Save trained model to disk."""
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'hourly_patterns': self.hourly_patterns,
                'operating_hours': self.operating_hours,
                'metrics': self.metrics,
                'outlet_code': self.outlet_code
            }, f)
        
        logger.info(f"✓ Model saved: {path}")
    
    def load_model(self, path: str):
        """Load trained model from disk."""
        
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.hourly_patterns = data['hourly_patterns']
            self.operating_hours = data['operating_hours']
            self.metrics = data.get('metrics', {})
            
        logger.info(f"✓ Model loaded: {path}")
