"""
Core modules for K2-QSR platform.
Contains shared utilities, database connections, and configuration.
"""

from backend.core.database import get_db_engine, get_db_session
from backend.core.config import settings

__all__ = [
    "get_db_engine",
    "get_db_session",
    "settings",
]
