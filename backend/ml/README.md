# K2 AI ML Module - Phase 1: Project Cleanup & Data Validation

This directory contains the clean, production-ready ML project structure for the K2 AI demand forecasting system.

## 📁 Directory Structure

```
backend/ml/
├── config.py                    # Configuration and constants
├── data_loader.py               # Load data from database
├── validate_data.py             # Validate data quality
├── explore_data.py              # Generate EDA visualizations
├── models/
│   ├── __init__.py
│   └── saved/                   # Saved model files
├── utils/
│   ├── __init__.py
│   ├── metrics.py               # Evaluation metrics
│   └── visualization.py         # Plotting utilities
└── __init__.py

outputs/
├── forecasts/                   # Generated forecast files
├── plots/
│   └── eda/                     # Exploratory data analysis plots
└── validation/                  # Validation reports

logs/                            # Execution logs
```

## 🚀 Quick Start

### 1. Setup Configuration

First, ensure your `.env` file in the project root contains:
```
DATABASE_URL=postgresql://...
```

### 2. Run Configuration (Creates Directories)

```bash
python backend/ml/config.py
```

This will:
- Load configuration
- Create all required directories
- Verify database connection

### 3. Test Data Loader

```bash
python backend/ml/data_loader.py
```

This will:
- Connect to database
- Load data summary
- Test all data loading functions

### 4. Run Data Validation

```bash
python backend/ml/validate_data.py
```

This will:
- Validate database connection
- Check data volume
- Verify date continuity
- Check data quality
- Validate business logic
- Generate validation report in `outputs/validation/`

## 📊 Files Overview

### `config.py`
- Central configuration file
- Database settings
- Date ranges for train/val/test splits
- Path definitions
- Business constants

### `data_loader.py`
- `DataLoader` class for database queries
- Methods to load:
  - Daily sales data
  - Weather data
  - Holidays
  - Outlet information
- Supports train/val/test splits

### `validate_data.py`
- `DataValidator` class
- Comprehensive validation checks:
  1. Database connection
  2. Data volume
  3. Date continuity
  4. Data quality
  5. Business logic
  6. Data relationships
- Generates validation report

### `explore_data.py`
- EDA visualization generator
- Creates plots for:
  - Daily revenue trends
  - Outlet comparisons
  - Weekend effects
  - Holiday impacts
  - Weather correlations
  - Seasonality patterns

### `utils/metrics.py`
- Forecast accuracy metrics:
  - MAE, RMSE
  - MAPE, sMAPE
  - R² Score

### `utils/visualization.py`
- Plotting utilities for:
  - Forecast vs Actual
  - Confidence intervals
  - Residuals analysis
  - Feature importance

## ✅ Success Criteria

Phase 1 is complete when:
- [x] All folders created
- [ ] config.py runs without errors
- [ ] data_loader.py successfully loads all data
- [ ] validate_data.py passes all critical checks (issues = 0)
- [ ] Validation report generated

## 📝 Next Steps

After Phase 1 completion, proceed to:
- Phase 2: Exploratory Data Analysis (EDA)
- Phase 3: Feature Engineering
- Phase 4: Model Training
- Phase 5: Model Evaluation & Deployment

## 🔧 Requirements

All dependencies are listed in `requirements.txt`:
- pandas, numpy
- psycopg2-binary (for PostgreSQL)
- python-dotenv
- matplotlib, seaborn
- scikit-learn, xgboost, prophet (for ML models)
