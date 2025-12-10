"""
Start the K2 AI Forecasting API Server

Usage:
    python start_api.py
"""

import uvicorn
from backend.api.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "backend.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
