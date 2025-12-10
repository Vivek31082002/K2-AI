"""
Simple Prophet-based sales forecasting model for QSR

Features used:
- Date (ds)
- Revenue (y)
- Is Weekend (binary regressor)
- Is Holiday (binary regressor)
"""

"""
Simple Prophet-based sales forecasting model for QSR.

Features used:
- Date (ds)
- Revenue (y)
- Is Weekend (binary regressor)
- Is Holiday (binary regressor)
"""

from typing import Dict, Optional
from datetime import datetime, timedelta
from pathlib import Path
import pickle

import pandas as pd
import numpy as np
from prophet import Prophet
from sqlalchemy import text, Engine

from backend.core.database import get_db_engine
from backend.ml.config import MODEL_CONFIG, BASE_DIR
from backend.ml.utils.metrics import calculate_mape, calculate_rmse, calculate_r2


class SimpleSalesForecaster:
    """
    Simple Prophet-based sales forecasting model for QSR.
    
    Features used:
    - Date (ds)
    - Revenue (y)
    - Is Weekend (binary regressor)
    - Is Holiday (binary regressor)
    
    Attributes:
        outlet_code (str): Outlet identifier (e.g., 'PP001')
        model (Prophet): Trained Prophet model
        training_data (pd.DataFrame): Historical data used for training
        metrics (dict): Model performance metrics
    """
    
    def __init__(self, outlet_code):
        """
        Initialize forecaster for specific outlet
        
        Args:
            outlet_code (str): Outlet code (e.g., 'PP001')
        """
        self.outlet_code = outlet_code
        self.model: Optional[Prophet] = None
        self.training_data: Optional[pd.DataFrame] = None
        self.metrics: Dict = {}
        
        # Use unified database connection
        self.engine: Engine = get_db_engine()
    
    def load_data(self, start_date='2024-07-01', end_date='2024-12-31'):
        """
        Load and prepare data from database
        
        Args:
            start_date (str): Start date in 'YYYY-MM-DD' format
            end_date (str): End date in 'YYYY-MM-DD' format
        
        Returns:
            pd.DataFrame with columns: ds, y, is_weekend, is_holiday
        """
        # Use daily_sales_summary for more reliable aggregated data
        query = text("""
            SELECT 
                dss.summary_date as ds,
                dss.total_revenue as y,
                CASE WHEN dss.is_weekend = true THEN 1 ELSE 0 END as is_weekend,
                CASE WHEN dss.is_holiday = true THEN 1 ELSE 0 END as is_holiday
            FROM daily_sales_summary dss
            JOIN outlets out ON dss.outlet_id = out.id
            WHERE out.outlet_code = :outlet_code
              AND dss.summary_date BETWEEN :start_date AND :end_date
            ORDER BY dss.summary_date
        """)
        
        df = pd.read_sql(
            query, 
            self.engine, 
            params={
                'outlet_code': self.outlet_code,
                'start_date': start_date,
                'end_date': end_date
            }
        )
        
        # Convert date column
        df['ds'] = pd.to_datetime(df['ds'])
        
        # Ensure we have all dates in range (fill missing dates with 0 revenue)
        date_range = pd.date_range(start=start_date, end=end_date, freq='D')
        df_full = pd.DataFrame({'ds': date_range})
        df = df_full.merge(df, on='ds', how='left')
        df['y'] = df['y'].fillna(0)
        
        # Recalculate is_weekend and is_holiday for all dates (in case of missing data)
        df['is_weekend'] = df['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        
        # Get holidays for the date range (in case daily_sales_summary doesn't have them)
        holiday_query = text("""
            SELECT DISTINCT event_date
            FROM holidays_events
            WHERE event_date BETWEEN :start_date AND :end_date
              AND is_active = true
        """)
        holidays_df = pd.read_sql(
            holiday_query,
            self.engine,
            params={'start_date': start_date, 'end_date': end_date}
        )
        if not holidays_df.empty:
            holidays_df['event_date'] = pd.to_datetime(holidays_df['event_date'])
            holiday_dates = set(holidays_df['event_date'].dt.date)
            # Update is_holiday from holidays table if not already set
            df['is_holiday'] = df['ds'].dt.date.isin(holiday_dates).astype(int)
        else:
            df['is_holiday'] = df.get('is_holiday', 0).fillna(0).astype(int)
        
        return df[['ds', 'y', 'is_weekend', 'is_holiday']]
    
    def prepare_features(self, df):
        """
        Create features required by Prophet
        
        - Rename columns to Prophet format (ds, y)
        - Create is_weekend column (1 for Sat/Sun, 0 otherwise)
        - Create is_holiday column from holidays table
        - Validate data types
        
        Args:
            df (pd.DataFrame): Input dataframe
        
        Returns:
            pd.DataFrame ready for Prophet
        """
        # Ensure ds is datetime
        if not pd.api.types.is_datetime64_any_dtype(df['ds']):
            df['ds'] = pd.to_datetime(df['ds'])
        
        # Ensure y is numeric
        df['y'] = pd.to_numeric(df['y'], errors='coerce').fillna(0)
        
        # Ensure regressors are integers (0 or 1)
        df['is_weekend'] = df['is_weekend'].astype(int)
        df['is_holiday'] = df['is_holiday'].astype(int)
        
        # Remove any rows with invalid dates
        df = df.dropna(subset=['ds'])
        
        # Sort by date
        df = df.sort_values('ds').reset_index(drop=True)
        
        return df[['ds', 'y', 'is_weekend', 'is_holiday']]
    
    def train(self, train_data):
        """
        Train Prophet model
        
        Steps:
        1. Initialize Prophet with config
        2. Add weekend regressor
        3. Add holiday regressor
        4. Fit model
        5. Calculate training metrics
        
        Args:
            train_data (pd.DataFrame): Training data with columns ds, y, is_weekend, is_holiday
        
        Returns:
            dict with training metrics
        """
        # Prepare data
        train_data = self.prepare_features(train_data.copy())
        self.training_data = train_data
        
        # Initialize Prophet
        self.model = Prophet(
            seasonality_mode=MODEL_CONFIG['seasonality_mode'],
            yearly_seasonality=MODEL_CONFIG['yearly_seasonality'],
            weekly_seasonality=MODEL_CONFIG['weekly_seasonality'],
            daily_seasonality=MODEL_CONFIG['daily_seasonality'],
            changepoint_prior_scale=MODEL_CONFIG['changepoint_prior_scale'],
            interval_width=MODEL_CONFIG['interval_width'],
            uncertainty_samples=MODEL_CONFIG.get('uncertainty_samples', 1000),
            n_changepoints=MODEL_CONFIG.get('n_changepoints', 25),
            seasonality_prior_scale=MODEL_CONFIG.get('seasonality_prior_scale', 10.0)
        )
        
        # Add regressors
        self.model.add_regressor('is_weekend')
        self.model.add_regressor('is_holiday')
        
        # Fit model
        self.model.fit(train_data)
        
        # Calculate training metrics (fit on training data)
        train_forecast = self.model.predict(train_data[['ds', 'is_weekend', 'is_holiday']])
        
        self.metrics = {
            'mape': calculate_mape(train_data['y'].values, train_forecast['yhat'].values),
            'rmse': calculate_rmse(train_data['y'].values, train_forecast['yhat'].values),
            'r2': calculate_r2(train_data['y'].values, train_forecast['yhat'].values)
        }
        
        return self.metrics
    
    def predict(self, periods=7):
        """
        Generate forecast for next N days
        
        Args:
            periods (int): Number of days to forecast
        
        Returns:
            pd.DataFrame with columns:
                - ds: date
                - yhat: predicted revenue
                - yhat_lower: lower confidence bound
                - yhat_upper: upper confidence bound
                - day_name: Monday, Tuesday, etc.
                - is_weekend: boolean
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Create future dates
        last_date = self.training_data['ds'].max()
        future_dates = pd.date_range(
            start=last_date + timedelta(days=1),
            periods=periods,
            freq='D'
        )
        
        # Create future dataframe with regressors
        future = pd.DataFrame({'ds': future_dates})
        future['is_weekend'] = future['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        
        # Get holidays for future dates
        holiday_query = text("""
            SELECT DISTINCT event_date
            FROM holidays_events
            WHERE event_date BETWEEN :start_date AND :end_date
              AND is_active = true
        """)
        holidays_df = pd.read_sql(
            holiday_query,
            self.engine,
            params={
                'start_date': future_dates[0].date(),
                'end_date': future_dates[-1].date()
            }
        )
        if not holidays_df.empty:
            holidays_df['event_date'] = pd.to_datetime(holidays_df['event_date'])
            holiday_dates = set(holidays_df['event_date'].dt.date)
            future['is_holiday'] = future['ds'].dt.date.isin(holiday_dates).astype(int)
        else:
            future['is_holiday'] = 0
        
        # Generate forecast
        forecast = self.model.predict(future)
        
        # Add additional columns
        forecast['day_name'] = forecast['ds'].dt.day_name()
        forecast['is_weekend'] = future['is_weekend']
        
        # Ensure all predictions are positive
        forecast['yhat'] = forecast['yhat'].clip(lower=0)
        forecast['yhat_lower'] = forecast['yhat_lower'].clip(lower=0)
        forecast['yhat_upper'] = forecast['yhat_upper'].clip(lower=0)
        
        return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper', 'day_name', 'is_weekend']]
    
    def validate(self, test_data):
        """
        Validate model on test set
        
        Args:
            test_data (pd.DataFrame): Test data with columns ds, y, is_weekend, is_holiday
        
        Returns:
            dict with validation metrics (MAPE, RMSE, R²) and predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Prepare test data
        test_data = self.prepare_features(test_data.copy())
        
        # Generate predictions
        test_forecast = self.model.predict(
            test_data[['ds', 'is_weekend', 'is_holiday']]
        )
        
        predictions = test_forecast['yhat'].values
        actual = test_data['y'].values
        
        validation_metrics = {
            'mape': calculate_mape(actual, predictions),
            'rmse': calculate_rmse(actual, predictions),
            'r2': calculate_r2(actual, predictions),
            'predictions': predictions,
            'actual': actual
        }
        
        return validation_metrics
    
    def save_model(self, filepath):
        """
        Save trained model to disk (pickle)
        
        Args:
            filepath (str): Path to save model
        """
        if self.model is None:
            raise ValueError("No model to save. Train model first.")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save model
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'outlet_code': self.outlet_code,
                'training_data': self.training_data,
                'metrics': self.metrics
            }, f)
        
        print(f"✓ Model saved to {filepath}")
    
    def load_model(self, filepath):
        """
        Load pre-trained model from disk
        
        Args:
            filepath (str): Path to saved model
        """
        with open(filepath, 'rb') as f:
            saved_data = pickle.load(f)
        
        self.model = saved_data['model']
        self.outlet_code = saved_data['outlet_code']
        self.training_data = saved_data.get('training_data')
        self.metrics = saved_data.get('metrics', {})
        
        print(f"✓ Model loaded from {filepath}")
    
    def plot_forecast(self, forecast, save_path=None):
        """
        Create visualization of forecast
        
        Plot should show:
        - Historical data (dots)
        - Predictions (line)
        - Confidence intervals (shaded area)
        - Weekend markers (vertical lines or colors)
        
        Args:
            forecast (pd.DataFrame): Forecast dataframe from predict()
            save_path (str): Path to save plot (optional)
        """
        if self.training_data is None:
            raise ValueError("No training data available for plotting.")
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Plot historical data
        ax.plot(
            self.training_data['ds'],
            self.training_data['y'],
            'ko',
            markersize=3,
            alpha=0.5,
            label='Historical Data'
        )
        
        # Plot forecast
        ax.plot(
            forecast['ds'],
            forecast['yhat'],
            'b-',
            linewidth=2,
            label='Forecast'
        )
        
        # Plot confidence intervals
        interval_pct = int(MODEL_CONFIG['interval_width'] * 100)
        ax.fill_between(
            forecast['ds'],
            forecast['yhat_lower'],
            forecast['yhat_upper'],
            alpha=0.3,
            color='blue',
            label=f'{interval_pct}% Confidence Interval'
        )
        
        # Mark weekends
        weekend_dates = forecast[forecast['is_weekend'] == 1]['ds']
        for date in weekend_dates:
            ax.axvline(x=date, color='orange', linestyle='--', alpha=0.3, linewidth=1)
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Revenue (₹)', fontsize=12)
        ax.set_title(f'Sales Forecast - {self.outlet_code}', fontsize=14, fontweight='bold')
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x/1000:.0f}K'))
        
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Plot saved to {save_path}")
        
        plt.close()
    
    def close(self):
        """Close database connection"""
        if hasattr(self, 'engine'):
            self.engine.dispose()
