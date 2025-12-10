"""
Common Schemas
"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    timestamp: datetime
    version: str
    models_loaded: int


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str
    detail: str
    timestamp: datetime
    request_id: Optional[str] = None
