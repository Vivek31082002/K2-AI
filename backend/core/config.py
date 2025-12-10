"""
Unified configuration module for K2-QSR platform.

Consolidates settings from both API and ML modules into a single source of truth.
"""

import os
from typing import List, Optional
from datetime import date
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Get project root directory
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables from project root
env_path = os.path.join(_PROJECT_ROOT, '.env')
if os.path.exists(env_path):
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    APP_NAME: str = "K2 AI Forecasting API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Database
    DATABASE_URL: Optional[str] = os.getenv('DATABASE_URL')
    DB_PASSWORD: Optional[str] = os.getenv('DB_PASSWORD', '')
    
    # Security
    API_KEY_ENABLED: bool = False
    API_KEYS: List[str] = []
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # ML Models
    MODELS_PATH: str = "backend/ml/models/saved"
    DEFAULT_FORECAST_DAYS: int = 7
    MAX_FORECAST_DAYS: int = 30
    
    # Data Configuration
    DATA_START_DATE: date = date(2024, 7, 1)
    DATA_END_DATE: date = date(2024, 12, 31)
    
    # Train/Val/Test Split Dates
    TRAIN_END_DATE: date = date(2024, 11, 23)      # 80% for training
    VAL_START_DATE: date = date(2024, 11, 24)
    VAL_END_DATE: date = date(2024, 12, 7)         # 7.5% for validation
    TEST_START_DATE: date = date(2024, 12, 8)
    TEST_END_DATE: date = date(2024, 12, 31)       # 12.5% for testing
    
    # Model Configuration
    FORECAST_HORIZON: int = 7  # Days to forecast ahead
    CONFIDENCE_INTERVAL: float = 0.95
    
    # Business Constants
    WEEKEND_DAYS: List[int] = [5, 6]  # Saturday, Sunday
    PEAK_HOURS: List[int] = [12, 13, 19, 20, 21]  # Lunch and dinner
    ACCEPTABLE_MAPE: float = 20.0  # Maximum acceptable MAPE percentage
    
    # Expected data metrics (for validation)
    EXPECTED_OUTLETS: int = 5
    MIN_ORDERS: int = 300000
    MIN_REVENUE: int = 100000000  # ₹10 crore
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/api/api.log"
    
    # File Paths
    BASE_DIR: str = _PROJECT_ROOT
    ML_DIR: str = os.path.join(_PROJECT_ROOT, 'backend', 'ml')
    OUTPUTS_DIR: str = os.path.join(_PROJECT_ROOT, 'outputs')
    FORECASTS_DIR: str = os.path.join(_PROJECT_ROOT, 'outputs', 'forecasts')
    PLOTS_DIR: str = os.path.join(_PROJECT_ROOT, 'outputs', 'plots')
    REPORTS_DIR: str = os.path.join(_PROJECT_ROOT, 'outputs', 'reports')
    LOGS_DIR: str = os.path.join(_PROJECT_ROOT, 'logs')
    
    # All Outlets List
    ALL_OUTLETS: List[str] = ['PP001', 'PP002', 'PP003', 'PP004', 'PP005']
    
    class Config:
        env_file = ".env"
        extra = "ignore"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Create directories if they don't exist
for directory in [
    settings.MODELS_PATH,
    settings.FORECASTS_DIR,
    settings.PLOTS_DIR,
    settings.REPORTS_DIR,
    settings.LOGS_DIR,
    os.path.join(settings.PLOTS_DIR, 'eda'),
    os.path.join(settings.OUTPUTS_DIR, 'validation'),
]:
    os.makedirs(directory, exist_ok=True)
