# K2 AI Forecasting API

Production-ready REST API for QSR sales forecasting and business intelligence.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements/api.txt
```

### 2. Start the Server

```bash
# Option 1: Using the startup script
python start_api.py

# Option 2: Using uvicorn directly
uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000

# Option 3: Using Python module
python -m backend.api.main
```

### 3. Access the API

- **API Root**: http://localhost:8000/
- **Interactive Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health Check
- `GET /health` - Basic health check
- `GET /health/ready` - Readiness check (verifies models are accessible)

### Forecasts
- `POST /forecast` - Generate forecast (with request body)
- `GET /forecast/{outlet_code}?days=7` - Quick forecast (GET request)

## Example Requests

### Generate Forecast (POST)

```bash
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{
    "outlet_code": "PP001",
    "forecast_days": 7,
    "include_confidence": true
  }'
```

### Quick Forecast (GET)

```bash
curl http://localhost:8000/forecast/PP001?days=7
```

## Configuration

Edit `backend/api/config.py` or set environment variables:

- `API_HOST` - Server host (default: 0.0.0.0)
- `API_PORT` - Server port (default: 8000)
- `RATE_LIMIT_ENABLED` - Enable rate limiting (default: True)
- `RATE_LIMIT_REQUESTS` - Requests per window (default: 100)
- `RATE_LIMIT_WINDOW` - Time window in seconds (default: 60)

## Project Structure

```
backend/api/
├── main.py              # FastAPI app entry point
├── config.py            # Configuration settings
├── routers/             # API route handlers
│   ├── health.py        # Health check endpoints
│   └── forecast.py      # Forecast endpoints
├── schemas/             # Pydantic models
│   ├── common.py        # Shared schemas
│   └── forecast_schemas.py  # Forecast request/response models
├── services/            # Business logic
│   └── forecast_service.py  # Forecast generation service
├── middleware/          # Middleware components
│   └── rate_limiting.py # Rate limiting setup
└── utils/               # Utilities
    └── model_loader.py  # ML model loading and caching
```

## Features

✅ RESTful API with FastAPI
✅ Request/response validation with Pydantic
✅ Model caching for performance
✅ Rate limiting
✅ CORS support
✅ Comprehensive error handling
✅ Interactive API documentation
✅ Health checks
✅ Logging

## Next Steps

See Phase 5 Part 2 for:
- Business insights generation
- Inventory optimization
- Staffing recommendations
- Multi-outlet batch forecasting
- Advanced analytics endpoints
