"""
Rate Limiting Middleware
"""

from slowapi import Limiter
from slowapi.util import get_remote_address
from backend.api.config import settings


# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{settings.RATE_LIMIT_REQUESTS}/{settings.RATE_LIMIT_WINDOW}seconds"]
    if settings.RATE_LIMIT_ENABLED else []
)
