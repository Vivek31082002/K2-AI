"""
ML Configuration - Now uses unified core config.

This module is kept for backward compatibility and ML-specific constants.
New code should import from backend.core.config for shared settings.
"""

import os
from typing import Dict, List
from backend.core.config import settings

# Re-export settings for backward compatibility
DATABASE_URL = settings.DATABASE_URL
BASE_DIR = settings.BASE_DIR
ML_DIR = settings.ML_DIR
MODELS_DIR = os.path.join(ML_DIR, 'models', 'saved')
OUTPUTS_DIR = settings.OUTPUTS_DIR
FORECASTS_DIR = settings.FORECASTS_DIR
PLOTS_DIR = settings.PLOTS_DIR
REPORTS_DIR = settings.REPORTS_DIR
LOGS_DIR = settings.LOGS_DIR

# Data Configuration
DATA_START_DATE = settings.DATA_START_DATE
DATA_END_DATE = settings.DATA_END_DATE
TRAIN_END_DATE = settings.TRAIN_END_DATE
VAL_START_DATE = settings.VAL_START_DATE
VAL_END_DATE = settings.VAL_END_DATE
TEST_START_DATE = settings.TEST_START_DATE
TEST_END_DATE = settings.TEST_END_DATE

# Model Configuration
FORECAST_HORIZON = settings.FORECAST_HORIZON
CONFIDENCE_INTERVAL = settings.CONFIDENCE_INTERVAL

# Expected data metrics
EXPECTED_OUTLETS = settings.EXPECTED_OUTLETS
EXPECTED_DAYS = (DATA_END_DATE - DATA_START_DATE).days + 1
MIN_ORDERS = settings.MIN_ORDERS
MIN_REVENUE = settings.MIN_REVENUE

# Business Constants
WEEKEND_DAYS = settings.WEEKEND_DAYS
PEAK_HOURS = settings.PEAK_HOURS
ACCEPTABLE_MAPE = settings.ACCEPTABLE_MAPE

# ============================================================================
# PHASE 3: Simple Forecasting Model Configuration
# ============================================================================

# Database Configuration (for direct psycopg2 connections if needed)
# Note: Primary connection uses DATABASE_URL from environment
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'k2_ai_qsr',
    'user': 'postgres',
    'password': settings.DB_PASSWORD or ''
}

# Model Configuration
MODEL_CONFIG = {
    'test_size': 0.2,              # 20% of data for testing
    'validation_days': 14,          # Last 14 days for validation
    'forecast_horizon': 7,          # Predict next 7 days
    'seasonality_mode': 'multiplicative',
    'changepoint_prior_scale': 0.1,  # Increased from 0.05 for more flexibility
    'interval_width': 0.80,         # 80% confidence intervals (more reasonable than 95%)
    'uncertainty_samples': 1000,    # More samples for smoother confidence bands
    'yearly_seasonality': False,    # Only 6 months data
    'weekly_seasonality': True,     # Strong weekly pattern
    'daily_seasonality': False,
    'n_changepoints': 15,           # Reduced from 25 for smoother trends
    'seasonality_prior_scale': 10.0  # Allow stronger seasonality
}

# Business Rules
BUSINESS_RULES = {
    'min_daily_revenue': 50000,     # Alert if below ₹50k
    'max_daily_revenue': 1000000,   # Alert if above ₹10L (anomaly)
    'weekend_boost_expected': 1.3,  # 30% weekend boost expected
}

# File Paths (relative to project root)
PATHS = {
    'models': 'backend/ml/models/saved/',
    'forecasts': 'outputs/forecasts/',
    'plots': 'outputs/plots/'
}

# Target Metrics
TARGET_METRICS = {
    'mape_acceptable': 25.0,        # MAPE < 25% is acceptable
    'mape_good': 15.0,              # MAPE < 15% is good
    'mape_excellent': 10.0          # MAPE < 10% is excellent
}

# ============================================================================
# PHASE 4: Enhanced Forecasting Model Configuration
# ============================================================================

# Enhanced Model Configuration
ENHANCED_MODEL_CONFIG = {
    'test_size': 0.2,
    'validation_days': 14,
    'forecast_horizon': 7,
    'seasonality_mode': 'multiplicative',
    'changepoint_prior_scale': 0.05,
    'interval_width': 0.80,              # Reduced from 0.95 (tighter intervals)
    'uncertainty_samples': 1000,         # More samples for stability
    'yearly_seasonality': False,         # Only 6 months of data
    'weekly_seasonality': True,
    'daily_seasonality': False,
    'n_changepoints': 15,
    'seasonality_prior_scale': 10.0
}

# Weather Feature Configuration
WEATHER_CONFIG = {
    'use_temperature': True,
    'use_rain': True,
    'use_condition': True,
    'temperature_scaling': 'minmax',     # normalize or minmax
    'rain_threshold': 5.0,               # mm - consider significant rain
}

# Lag Features Configuration
LAG_FEATURES_CONFIG = {
    'use_lag_features': True,
    'lag_days': [7, 14],                 # Last week, 2 weeks ago
    'rolling_windows': [7, 14, 30],      # 7-day, 14-day, 30-day averages
    'use_payday_flags': True,
    'paydays': [5, 15, 25],              # Common paydays in India
}

# All Outlets List (re-export from settings)
ALL_OUTLETS = settings.ALL_OUTLETS

OUTLET_INFO = {
    'PP001': {'city': 'Mumbai', 'expected_avg': 342000},
    'PP002': {'city': 'Mumbai', 'expected_avg': 288000},
    'PP003': {'city': 'Delhi', 'expected_avg': 332000},
    'PP004': {'city': 'Bangalore', 'expected_avg': 297000},
    'PP005': {'city': 'Pune', 'expected_avg': 242000},
}

# Feature Sets (for progressive testing)
FEATURE_SETS = {
    'basic': ['is_weekend', 'is_holiday'],
    'weather': ['is_weekend', 'is_holiday', 'temperature_normalized', 'rain_mm', 'is_rainy'],
    'lag': ['is_weekend', 'is_holiday', 'lag_7', 'rolling_avg_7'],
    'full': ['is_weekend', 'is_holiday', 'temperature_normalized', 'rain_mm', 'is_rainy',
             'lag_7', 'rolling_avg_7', 'is_payday']
}

# Target Metrics for Phase 4
PHASE4_TARGETS = {
    'mape_per_outlet': 15.0,            # Each outlet should have < 15% MAPE
    'average_mape': 13.0,               # Average across all outlets
    'min_r2': 0.65,                     # Minimum R² for any outlet
    'max_training_time': 180,           # 3 minutes for all 5 outlets
}

# Feature Importance Thresholds
FEATURE_IMPORTANCE_CONFIG = {
    'min_impact_percentage': 5.0,       # Features with < 5% impact are minor
    'significant_impact': 15.0,         # Features with > 15% impact are major
}

# Create directories if they don't exist (already done in core.config, but ensure here too)
for directory in [MODELS_DIR, FORECASTS_DIR, PLOTS_DIR, REPORTS_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)
