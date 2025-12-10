"""
Feature Engineering Utilities

Creates advanced features for enhanced forecasting:

- Weather features (temperature, rain, conditions)
- Lag features (previous days)
- Rolling averages
- Payday indicators
- Seasonal indicators

Author: K2 AI Team
Date: December 2024
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """
    Feature engineering for sales forecasting.
    
    Transforms raw data into features that improve model accuracy.
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize feature engineer with configuration.
        
        Args:
            config: Dictionary with feature engineering settings
        """
        self.config = config or {}
        
    def add_weather_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add weather-related features.
        
        Features added:
        - temperature (normalized)
        - rain_mm (rainfall in millimeters)
        - is_rainy (binary: rain > 5mm)
        - condition_encoded (sunny=0, cloudy=1, rainy=2)
        
        Args:
            df: DataFrame with 'temperature', 'rain_mm', 'condition' columns
            
        Returns:
            DataFrame with added weather features
        """
        logger.info("Adding weather features...")
        
        # Normalize temperature (0-1 scale)
        if 'temperature' in df.columns or 'temperature_celsius' in df.columns:
            temp_col = 'temperature_celsius' if 'temperature_celsius' in df.columns else 'temperature'
            if df[temp_col].notna().sum() > 0:
                temp_min = df[temp_col].min()
                temp_max = df[temp_col].max()
                if temp_max > temp_min:
                    df['temperature_normalized'] = (
                        (df[temp_col] - temp_min) / (temp_max - temp_min)
                    )
                else:
                    df['temperature_normalized'] = 0.5
            else:
                df['temperature_normalized'] = 0.5
        
        # Rain indicator
        rain_col = 'precipitation_mm' if 'precipitation_mm' in df.columns else 'rain_mm'
        if rain_col in df.columns:
            rain_threshold = self.config.get('rain_threshold', 5.0)
            df['is_rainy'] = (df[rain_col] > rain_threshold).astype(int)
            # Also keep rain_mm for consistency
            if rain_col != 'rain_mm':
                df['rain_mm'] = df[rain_col]
        elif 'rain_mm' not in df.columns:
            df['rain_mm'] = 0.0
            df['is_rainy'] = 0
        
        # Condition encoding
        if 'condition' in df.columns:
            condition_map = {'Sunny': 0, 'sunny': 0, 'Cloudy': 1, 'cloudy': 1, 
                           'Rainy': 2, 'rainy': 2, 'Stormy': 2, 'stormy': 2}
            df['condition_encoded'] = df['condition'].map(condition_map).fillna(0)
        else:
            df['condition_encoded'] = 0
        
        logger.info(f"✓ Weather features added: {df.shape[1]} total columns")
        return df
    
    def add_lag_features(self, df: pd.DataFrame, 
                        target_col: str = 'y',
                        lag_days: List[int] = [7, 14]) -> pd.DataFrame:
        """
        Add lag features (previous days' values).
        
        Features added:
        - lag_7: Revenue from 7 days ago
        - lag_14: Revenue from 14 days ago
        - lag_7_diff: Change from 7 days ago
        
        Args:
            df: DataFrame with date index and target column
            target_col: Name of column to create lags for
            lag_days: List of lag periods (e.g., [7, 14] for 1 week, 2 weeks)
            
        Returns:
            DataFrame with added lag features
        """
        logger.info(f"Adding lag features for periods: {lag_days}...")
        
        df = df.sort_values('ds').reset_index(drop=True)
        
        for lag in lag_days:
            # Lag value
            df[f'lag_{lag}'] = df[target_col].shift(lag)
            
            # Lag difference (change from N days ago)
            df[f'lag_{lag}_diff'] = df[target_col] - df[target_col].shift(lag)
        
        # Fill NaN values in lag features with median
        lag_cols = [col for col in df.columns if 'lag_' in col]
        for col in lag_cols:
            if df[col].notna().sum() > 0:
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[target_col].median())
        
        logger.info(f"✓ Lag features added: {len(lag_cols)} features")
        return df
    
    def add_rolling_features(self, df: pd.DataFrame,
                           target_col: str = 'y',
                           windows: List[int] = [7, 14, 30]) -> pd.DataFrame:
        """
        Add rolling average features.
        
        Features added:
        - rolling_avg_7: 7-day moving average
        - rolling_avg_14: 14-day moving average
        - rolling_avg_30: 30-day moving average
        - rolling_std_7: 7-day standard deviation
        
        Args:
            df: DataFrame with date index and target column
            target_col: Name of column to calculate rolling stats for
            windows: List of window sizes
            
        Returns:
            DataFrame with added rolling features
        """
        logger.info(f"Adding rolling features for windows: {windows}...")
        
        df = df.sort_values('ds').reset_index(drop=True)
        
        for window in windows:
            # Rolling average
            df[f'rolling_avg_{window}'] = (
                df[target_col].rolling(window=window, min_periods=1).mean()
            )
            
            # Rolling standard deviation (volatility)
            df[f'rolling_std_{window}'] = (
                df[target_col].rolling(window=window, min_periods=1).std()
            )
            
            # Fill NaN with overall mean/std
            mean_val = df[target_col].mean()
            std_val = df[target_col].std() if df[target_col].std() > 0 else 1.0
            df[f'rolling_avg_{window}'] = df[f'rolling_avg_{window}'].fillna(mean_val)
            df[f'rolling_std_{window}'] = df[f'rolling_std_{window}'].fillna(std_val)
        
        logger.info(f"✓ Rolling features added: {len(windows) * 2} features")
        return df
    
    def add_payday_features(self, df: pd.DataFrame,
                          paydays: List[int] = [5, 15, 25]) -> pd.DataFrame:
        """
        Add payday indicator features.
        
        In India, common paydays are 5th, 15th, and 25th of month.
        Sales often spike around these dates.
        
        Features added:
        - is_payday: Binary indicator if day is a payday
        - days_since_payday: Days since last payday
        - days_to_payday: Days until next payday
        
        Args:
            df: DataFrame with 'ds' (date) column
            paydays: List of payday dates (e.g., [5, 15, 25])
            
        Returns:
            DataFrame with added payday features
        """
        logger.info(f"Adding payday features for days: {paydays}...")
        
        df['day_of_month'] = pd.to_datetime(df['ds']).dt.day
        df['is_payday'] = df['day_of_month'].isin(paydays).astype(int)
        
        # Days since last payday
        def days_since_payday(day):
            diffs = [(day - pd) % 30 for pd in paydays]
            return min(diffs)
        
        # Days to next payday
        def days_to_payday(day):
            diffs = [(pd - day) % 30 for pd in paydays]
            return min(diffs)
        
        df['days_since_payday'] = df['day_of_month'].apply(days_since_payday)
        df['days_to_payday'] = df['day_of_month'].apply(days_to_payday)
        
        logger.info("✓ Payday features added")
        return df
    
    def add_seasonal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add seasonal/temporal features.
        
        Features added:
        - month: Month number (1-12)
        - quarter: Quarter (1-4)
        - week_of_year: Week number (1-52)
        - is_month_start: First 5 days of month
        - is_month_end: Last 5 days of month
        
        Args:
            df: DataFrame with 'ds' (date) column
            
        Returns:
            DataFrame with added seasonal features
        """
        logger.info("Adding seasonal features...")
        
        df['month'] = pd.to_datetime(df['ds']).dt.month
        df['quarter'] = pd.to_datetime(df['ds']).dt.quarter
        df['week_of_year'] = pd.to_datetime(df['ds']).dt.isocalendar().week
        df['day_of_month'] = pd.to_datetime(df['ds']).dt.day
        
        # Month start/end indicators (pay cycles)
        df['is_month_start'] = (df['day_of_month'] <= 5).astype(int)
        df['is_month_end'] = (df['day_of_month'] >= 25).astype(int)
        
        logger.info("✓ Seasonal features added")
        return df
    
    def create_all_features(self, df: pd.DataFrame,
                          feature_set: str = 'full') -> pd.DataFrame:
        """
        Create all features based on selected feature set.
        
        Args:
            df: Raw DataFrame with basic columns
            feature_set: 'basic', 'weather', 'lag', or 'full'
            
        Returns:
            DataFrame with all requested features
        """
        logger.info(f"Creating feature set: {feature_set}")
        logger.info(f"Starting columns: {df.shape[1]}")
        
        # Always add seasonal features (they're cheap and helpful)
        df = self.add_seasonal_features(df)
        
        if feature_set in ['weather', 'full']:
            df = self.add_weather_features(df)
        
        if feature_set in ['lag', 'full']:
            df = self.add_lag_features(df)
            df = self.add_rolling_features(df)
        
        if feature_set == 'full':
            df = self.add_payday_features(df)
        
        logger.info(f"✓ Feature engineering complete: {df.shape[1]} total columns")
        return df
    
    def get_feature_list(self, feature_set: str = 'full') -> List[str]:
        """
        Get list of feature names for a given feature set.
        
        Args:
            feature_set: 'basic', 'weather', 'lag', or 'full'
            
        Returns:
            List of feature column names
        """
        from backend.ml.config import FEATURE_SETS
        return FEATURE_SETS.get(feature_set, FEATURE_SETS['basic'])

def test_feature_engineering():
    """Test feature engineering functions."""
    
    # Create sample data
    dates = pd.date_range('2024-07-01', '2024-12-31', freq='D')
    df = pd.DataFrame({
        'ds': dates,
        'y': np.random.randint(200000, 400000, len(dates)),
        'temperature_celsius': np.random.uniform(15, 35, len(dates)),
        'precipitation_mm': np.random.uniform(0, 20, len(dates)),
        'condition': np.random.choice(['Sunny', 'Cloudy', 'Rainy'], len(dates)),
        'is_weekend': [1 if d.dayofweek >= 5 else 0 for d in dates],
        'is_holiday': 0
    })
    
    # Test feature engineer
    engineer = FeatureEngineer()
    df_enhanced = engineer.create_all_features(df, feature_set='full')
    
    print(f"Original columns: {len(df.columns)}")
    print(f"Enhanced columns: {len(df_enhanced.columns)}")
    print(f"New features: {list(set(df_enhanced.columns) - set(df.columns))}")
    
    assert len(df_enhanced.columns) > len(df.columns), "Features not added!"
    print("✓ Feature engineering test passed")

if __name__ == '__main__':
    test_feature_engineering()
