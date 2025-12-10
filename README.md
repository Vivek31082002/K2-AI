# K2-QSR: AI-Powered Sales Forecasting Platform

A comprehensive machine learning platform for Quick Service Restaurant (QSR) sales forecasting, featuring advanced Prophet-based models, multi-outlet support, weather integration, and a production-ready REST API.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [ML Models](#ml-models)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Development Phases](#development-phases)
- [Contributing](#contributing)

## 🎯 Overview

K2-QSR is an end-to-end AI forecasting solution designed for QSR chains. It provides:

- **Multi-outlet forecasting** for 5+ restaurant locations
- **Advanced feature engineering** with weather, temporal, and historical features
- **Production-ready REST API** with FastAPI
- **Comprehensive analytics** and visualization
- **Model validation** and performance tracking

The platform uses Facebook Prophet for time series forecasting, enhanced with custom feature engineering to achieve MAPE (Mean Absolute Percentage Error) below 13% across all outlets.

## ✨ Features

### Core Capabilities

- ✅ **Multi-Outlet Forecasting**: Train and forecast for multiple restaurant locations simultaneously
- ✅ **Enhanced Prophet Models**: Custom Prophet implementation with 15+ engineered features
- ✅ **Weather Integration**: Temperature, rainfall, and weather condition impact analysis
- ✅ **Temporal Features**: Day-of-week, holidays, payday indicators, seasonal patterns
- ✅ **Historical Patterns**: 7-day and 14-day lags, rolling averages (7, 14, 30 days)
- ✅ **REST API**: FastAPI-based production API with rate limiting and validation
- ✅ **Custom Date Predictions**: Forecast revenue for specific dates or date ranges
- ✅ **Performance Analytics**: Feature importance analysis, outlet comparison, performance reports
- ✅ **Data Validation**: Comprehensive data quality checks and validation reports
- ✅ **Visualization**: EDA plots, forecast charts, performance dashboards

### Technical Features

- **Model Caching**: Efficient model loading and caching for API performance
- **Rate Limiting**: 100 requests per 60 seconds per endpoint
- **Error Handling**: Comprehensive error handling with detailed error messages
- **Logging**: Structured logging for debugging and monitoring
- **CORS Support**: Cross-origin resource sharing enabled
- **Interactive API Docs**: Swagger UI and ReDoc documentation

## 🏗️ Architecture

```
K2-QSR/
├── backend/
│   ├── api/              # FastAPI REST API
│   │   ├── routers/      # API endpoints
│   │   ├── services/     # Business logic
│   │   ├── schemas/      # Request/response models
│   │   ├── middleware/   # Rate limiting, CORS
│   │   └── utils/        # Model loading utilities
│   ├── ml/               # Machine Learning pipeline
│   │   ├── models/       # Forecasting models
│   │   ├── utils/        # Feature engineering, metrics, visualization
│   │   └── config.py     # ML configuration
│   ├── scripts/          # Data generation and utilities
│   └── database/         # Database schemas and seeds
├── outputs/              # Generated outputs
│   ├── forecasts/        # Forecast CSV files
│   ├── plots/            # Visualization charts
│   └── reports/          # Performance reports
├── requirements.txt      # Python dependencies
└── start_api.py         # API server startup script
```

### Data Flow

1. **Data Loading**: PostgreSQL database → `DataLoader` → Pandas DataFrame
2. **Feature Engineering**: Raw data → `FeatureEngineering` → 15+ features
3. **Model Training**: Training data → `EnhancedSalesForecaster` → Trained model (.pkl)
4. **Forecasting**: Future dates → Trained model → Revenue predictions
5. **API Serving**: HTTP request → `ForecastService` → JSON response

## 📦 Installation

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- pip

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd K2-QSR
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Key Dependencies:**
- `pandas>=2.0.0` - Data manipulation
- `numpy>=1.24.0` - Numerical computing
- `scikit-learn>=1.3.0` - Machine learning utilities
- `xgboost>=2.0.0` - Gradient boosting (optional)
- `prophet>=1.1.4` - Time series forecasting
- `fastapi>=0.100.0` - REST API framework
- `uvicorn>=0.23.0` - ASGI server
- `psycopg2-binary>=2.9.9` - PostgreSQL adapter
- `sqlalchemy>=2.0.0` - Database ORM
- `python-dotenv>=1.0.0` - Environment variables

### Step 3: Database Setup

1. Create PostgreSQL database:
```sql
CREATE DATABASE k2_ai_qsr;
```

2. Run database migrations (if available):
```bash
# Check backend/database/schemas/ for SQL files
psql -U postgres -d k2_ai_qsr -f backend/database/schemas/01_organizations_outlets.sql
# ... (run other schema files)
```

3. Seed sample data (if available):
```bash
psql -U postgres -d k2_ai_qsr -f backend/database/seeds/seed_sample_data.sql
```

### Step 4: Environment Configuration

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/k2_ai_qsr
DB_PASSWORD=your_password

# API Configuration (optional)
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
LOG_LEVEL=INFO
```

## 🚀 Quick Start

### 1. Train Models

Train models for all outlets:

```bash
python backend/ml/train_all_outlets.py
```

Train a single outlet:

```bash
python backend/ml/train_enhanced.py --outlet PP001 --features full
```

**Available outlets:** PP001, PP002, PP003, PP004, PP005

**Feature sets:**
- `basic` - Basic temporal features (weekend, holiday)
- `weather` - Weather features only
- `lag` - Historical lag features
- `full` - All features (recommended)

### 2. Generate Forecasts

**Standard 7-day forecast:**
```bash
python backend/ml/train_enhanced.py --outlet PP001
# Forecasts are automatically saved to outputs/forecasts/
```

**Custom date predictions:**
```bash
# Specific dates
python predict_custom_dates.py --outlet PP001 --dates 2024-12-25,2024-12-31,2025-01-01

# Date range
python predict_custom_dates.py --outlet PP001 --start 2024-12-20 --days 14
```

### 3. Start API Server

```bash
python start_api.py
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 4. Test API

```bash
# Health check
curl http://localhost:8000/health

# Generate forecast (GET)
curl http://localhost:8000/forecast/PP001?days=7

# Generate forecast (POST)
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{
    "outlet_code": "PP001",
    "forecast_days": 7,
    "include_confidence": true
  }'
```

## 📖 Usage

### Training Models

#### Single Outlet Training

```bash
python backend/ml/train_enhanced.py --outlet PP001 --features full
```

**Output:**
- Trained model: `backend/ml/models/saved/PP001_enhanced.pkl`
- Forecast CSV: `outputs/forecasts/PP001_enhanced_forecast.csv`
- Console metrics: MAPE, RMSE, R²

#### Multi-Outlet Training

```bash
python backend/ml/train_all_outlets.py
```

Trains all 5 outlets in parallel and generates:
- Individual model files for each outlet
- Comparison report: `outputs/reports/phase4_multi_outlet_report.txt`
- Comparison CSV: `outputs/forecasts/all_outlets_comparison.csv`
- Visualization: `outputs/plots/outlet_comparison.png`

### Feature Analysis

Analyze feature importance for an outlet:

```bash
python backend/ml/analyze_features.py --outlet PP001
```

**Output:**
- Feature importance rankings
- Visualization: `outputs/plots/feature_importance_PP001.png`

### Outlet Comparison

Compare performance across outlets:

```bash
python backend/ml/compare_outlets.py
```

**Output:**
- Performance comparison report
- Comparison charts
- Best practices identification

### Data Validation

Validate data quality:

```bash
python backend/ml/validate_data.py
```

**Output:**
- Validation report: `outputs/validation/data_validation_report.txt`
- Data quality metrics

### Exploratory Data Analysis

Generate EDA visualizations:

```bash
python backend/ml/explore_data.py
```

**Output:**
- 7 EDA plots in `outputs/plots/eda/`
- EDA summary: `outputs/validation/eda_summary.txt`

## 🔌 API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints

#### 1. Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-07T20:30:00",
  "version": "1.0.0"
}
```

#### 2. Readiness Check

**GET** `/health/ready`

Check if API is ready to serve requests (models loaded).

**Response:**
```json
{
  "status": "ready",
  "models_loaded": 5,
  "outlets_available": ["PP001", "PP002", "PP003", "PP004", "PP005"]
}
```

#### 3. Generate Forecast (POST)

**POST** `/forecast`

Generate revenue forecast for an outlet.

**Request Body:**
```json
{
  "outlet_code": "PP001",
  "forecast_days": 7,
  "include_confidence": true
}
```

**Response:**
```json
{
  "outlet_code": "PP001",
  "outlet_city": "Mumbai",
  "forecast_generated_at": "2024-12-07T20:30:00",
  "forecast_days": 7,
  "daily_forecasts": [
    {
      "date": "2024-12-14",
      "day_name": "Saturday",
      "predicted_revenue": 554116.56,
      "lower_bound": 536789.34,
      "upper_bound": 571443.78,
      "is_weekend": true
    }
  ],
  "summary": {
    "total_revenue": 2905887.0,
    "average_daily": 415127.0,
    "weekend_average": 547129.0,
    "weekday_average": 362326.0,
    "weekend_boost_percent": 51.0
  },
  "model_mape": 10.12
}
```

#### 4. Quick Forecast (GET)

**GET** `/forecast/{outlet_code}?days=7`

Quick forecast endpoint using GET request.

**Parameters:**
- `outlet_code` (path): Outlet code (PP001, PP002, etc.)
- `days` (query): Number of days to forecast (default: 7, max: 30)

**Example:**
```
GET /forecast/PP001?days=7
```

### Rate Limiting

- **Limit**: 100 requests per 60 seconds per endpoint
- **Headers**: Rate limit info included in response headers
- **Error**: Returns 429 (Too Many Requests) when exceeded

### Error Responses

**404 - Model Not Found:**
```json
{
  "detail": "Model not found for outlet PP001"
}
```

**400 - Bad Request:**
```json
{
  "detail": "Invalid outlet code: INVALID. Valid codes: ['PP001', 'PP002', ...]"
}
```

**429 - Rate Limit Exceeded:**
```json
{
  "detail": "Rate limit exceeded: 100 per 60 seconds"
}
```

## 🤖 ML Models

### Enhanced Sales Forecaster

The `EnhancedSalesForecaster` class implements a Prophet-based forecasting model with advanced feature engineering.

**Key Features:**
- Facebook Prophet for time series forecasting
- 15+ engineered features
- Automatic feature selection
- Confidence intervals
- Feature importance analysis

**Features Included:**

1. **Temporal Features:**
   - `is_weekend` - Weekend indicator
   - `is_holiday` - Holiday indicator
   - `day_of_week` - Day name (Monday-Sunday)
   - `month` - Month (1-12)
   - `quarter` - Quarter (1-4)
   - `week_of_year` - Week number

2. **Weather Features:**
   - `temperature` - Average temperature (°C)
   - `rain_mm` - Rainfall (mm)
   - `condition` - Weather condition (encoded)

3. **Historical Features:**
   - `lag_7` - 7-day lag
   - `lag_14` - 14-day lag
   - `lag_7_diff` - 7-day difference
   - `rolling_avg_7` - 7-day rolling average
   - `rolling_avg_14` - 14-day rolling average
   - `rolling_avg_30` - 30-day rolling average

4. **Business Features:**
   - `is_payday` - Payday indicator
   - `days_since_payday` - Days since last payday

### Model Performance

**Target Metrics (Phase 4):**
- **MAPE**: < 13% (average across outlets)
- **R²**: > 0.65 (average)
- **RMSE**: < ₹65,000 (average)

**Typical Performance:**
- MAPE: 10-13%
- R²: 0.65-0.75
- RMSE: ₹45,000-₹65,000

### Model Files

Trained models are saved as pickle files:
```
backend/ml/models/saved/
├── PP001_enhanced.pkl
├── PP002_enhanced.pkl
├── PP003_enhanced.pkl
├── PP004_enhanced.pkl
└── PP005_enhanced.pkl
```

Each model file contains:
- Trained Prophet model
- Feature engineering pipeline
- Training metadata
- Performance metrics

## 📁 Project Structure

```
K2-QSR/
├── backend/
│   ├── api/                          # REST API
│   │   ├── config.py                 # API configuration
│   │   ├── main.py                   # FastAPI app
│   │   ├── routers/                  # API endpoints
│   │   │   ├── health.py            # Health check endpoints
│   │   │   └── forecast.py          # Forecast endpoints
│   │   ├── services/                 # Business logic
│   │   │   └── forecast_service.py  # Forecast generation service
│   │   ├── schemas/                  # Request/response models
│   │   │   ├── common.py
│   │   │   └── forecast_schemas.py
│   │   ├── middleware/               # Middleware
│   │   │   └── rate_limiting.py     # Rate limiting
│   │   └── utils/                    # Utilities
│   │       └── model_loader.py      # Model loading & caching
│   ├── ml/                           # Machine Learning
│   │   ├── config.py                 # ML configuration
│   │   ├── data_loader.py            # Data loading from DB
│   │   ├── validate_data.py          # Data validation
│   │   ├── explore_data.py           # EDA generation
│   │   ├── train_enhanced.py         # Single outlet training
│   │   ├── train_all_outlets.py      # Multi-outlet training
│   │   ├── validate_enhanced.py      # Model validation
│   │   ├── analyze_features.py       # Feature importance
│   │   ├── compare_outlets.py        # Outlet comparison
│   │   ├── models/                   # Forecasting models
│   │   │   ├── enhanced_forecaster.py
│   │   │   ├── simple_forecaster.py
│   │   │   └── saved/                # Trained models
│   │   └── utils/                    # ML utilities
│   │       ├── feature_engineering.py
│   │       ├── metrics.py
│   │       └── visualization.py
│   ├── scripts/                      # Utility scripts
│   │   ├── generate_*.py            # Data generation
│   │   └── verify_*.py              # Data verification
│   └── database/                     # Database schemas
│       ├── schemas/                  # SQL schema files
│       └── seeds/                    # Seed data
├── outputs/                          # Generated outputs
│   ├── forecasts/                    # Forecast CSV files
│   ├── plots/                        # Visualization charts
│   │   └── eda/                     # EDA plots
│   ├── reports/                      # Performance reports
│   └── validation/                   # Validation reports
├── predict_custom_dates.py          # Custom date prediction script
├── start_api.py                     # API server startup
├── run_api_tests.py                 # API testing script
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
└── README.md                        # This file
```

## ⚙️ Configuration

### ML Configuration

Edit `backend/ml/config.py` to customize:

- **Data ranges**: Training/validation/test split dates
- **Model parameters**: Prophet hyperparameters
- **Feature sets**: Available feature combinations
- **Paths**: Model and output directories

### API Configuration

Edit `backend/api/config.py` or set environment variables:

- **Server**: Host and port
- **Rate limiting**: Requests per window
- **Models path**: Location of trained models
- **Logging**: Log level and file paths

### Environment Variables

Create `.env` file:

```env
# Database
DATABASE_URL=postgresql://user:password@host:port/database
DB_PASSWORD=password

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
LOG_LEVEL=INFO

# Optional
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

## 🧪 Testing

### API Testing

Run API test suite:

```bash
python run_api_tests.py
```

**Tests include:**
- Health check endpoints
- Forecast generation (GET and POST)
- Error handling
- Rate limiting
- Response validation

### Model Validation

Validate trained models:

```bash
python backend/ml/validate_enhanced.py
```

**Validation checks:**
- Model file existence
- Forecast generation
- Performance metrics
- Data quality

### Data Validation

Validate data quality:

```bash
python backend/ml/validate_data.py
```

**Checks:**
- Data completeness
- Date ranges
- Revenue ranges
- Missing values
- Outliers

## 📚 Documentation

All project documentation is organized in the `docs/` directory:

- **Setup Guides**: `docs/setup/` - Environment setup and configuration
- **Phase Documentation**: `docs/phases/` - Development phase details
- **API Documentation**: `docs/api/` - API testing and fixes
- **User Guides**: `docs/guides/` - How-to guides and tutorials
- **Refactoring**: `docs/refactoring/` - Project refactoring details
- **Troubleshooting**: `docs/troubleshooting/` - Common issues and solutions

See `docs/README.md` for a complete documentation index.

## 🐛 Troubleshooting

### Common Issues

#### 1. Model Not Found

**Error:** `Model not found for outlet PP001`

**Solution:**
```bash
# Train the model first
python backend/ml/train_enhanced.py --outlet PP001
```

#### 2. Database Connection Error

**Error:** `Connection refused` or `Authentication failed`

**Solution:**
- Check `.env` file has correct `DATABASE_URL`
- Verify PostgreSQL is running
- Test connection: `python test_db_connection.py`

#### 3. Port Already in Use

**Error:** `Address already in use` on port 8000

**Solution:**
```bash
# Option 1: Stop existing server
# Windows PowerShell:
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process

# Option 2: Use different port
uvicorn backend.api.main:app --port 8001
```

#### 4. Import Errors

**Error:** `ModuleNotFoundError: No module named 'backend'`

**Solution:**
- Ensure you're running from project root directory
- Check Python path includes project root
- Verify all dependencies installed: `pip install -r requirements.txt`

#### 5. Low Model Performance

**Issue:** MAPE > 15% or R² < 0.60

**Solutions:**
- Try different feature sets: `--features basic`, `--features weather`
- Check data quality: `python backend/ml/validate_data.py`
- Review feature importance: `python backend/ml/analyze_features.py --outlet PP001`
- Ensure sufficient training data (minimum 3 months)

#### 6. Slow API Response

**Issue:** API takes > 1 second to respond

**Solutions:**
- Models are cached after first load
- Check database connection performance
- Reduce forecast days if not needed
- Consider model optimization

## 📊 Development Phases

The project was developed in phases:

### Phase 1: Setup & Data Validation ✅
- Project structure
- Data loading and validation
- EDA visualization
- Configuration management

### Phase 2: Simple Forecasting ✅
- Basic Prophet model
- Single outlet support
- Simple feature engineering

### Phase 3: Enhanced Features ✅
- Advanced feature engineering
- Weather integration
- Historical patterns
- Improved accuracy

### Phase 4: Multi-Outlet System ✅
- Multi-outlet training
- Outlet comparison
- Feature importance analysis
- Performance reporting

### Phase 5: Production API ✅
- REST API with FastAPI
- Model caching
- Rate limiting
- Error handling
- API documentation

## 📈 Performance Metrics

### Model Accuracy

**Average Performance (All Outlets):**
- **MAPE**: 11-13%
- **R²**: 0.65-0.75
- **RMSE**: ₹45,000-₹65,000

**Best Performing Outlet:**
- MAPE: ~10%
- R²: ~0.75

### API Performance

- **Response Time**: < 500ms (cached models)
- **Throughput**: 100 requests/60 seconds
- **Uptime**: 99.9% (with proper deployment)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Test thoroughly
5. Commit: `git commit -m "Add new feature"`
6. Push: `git push origin feature/new-feature`
7. Create a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use type hints where possible
- Add docstrings to functions and classes
- Write tests for new features

## 📝 License

[Add your license information here]

## 📧 Contact & Support

For questions, issues, or contributions:
- Open an issue on GitHub
- Contact the development team

## 🙏 Acknowledgments

- Facebook Prophet for time series forecasting
- FastAPI for the excellent API framework
- PostgreSQL community for database support

---

**Last Updated:** December 2024  
**Version:** 1.0.0  
**Status:** Production Ready ✅
