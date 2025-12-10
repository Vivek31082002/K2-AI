"""
Unified database connection module for K2-QSR platform.

This module provides a single source of truth for database connections
using SQLAlchemy with connection pooling and proper error handling.
"""

import os
from typing import Optional
from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import QueuePool
import logging

from backend.core.config import settings

logger = logging.getLogger(__name__)

# Global engine instance (singleton pattern)
_engine: Optional[Engine] = None
_SessionLocal: Optional[sessionmaker] = None


def get_db_engine() -> Engine:
    """
    Get or create the database engine (singleton).
    
    Returns:
        SQLAlchemy Engine instance with connection pooling
        
    Raises:
        ValueError: If DATABASE_URL is not configured
        ConnectionError: If connection to database fails
    """
    global _engine
    
    if _engine is not None:
        return _engine
    
    database_url = settings.DATABASE_URL
    
    if not database_url:
        raise ValueError(
            "DATABASE_URL is not configured. "
            "Please ensure .env file exists in project root with DATABASE_URL. "
            "Example: DATABASE_URL=postgresql://user:password@host:port/database"
        )
    
    try:
        _engine = create_engine(
            database_url,
            poolclass=QueuePool,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,  # Verify connections before using
            pool_recycle=3600,   # Recycle connections after 1 hour
            echo=settings.DEBUG,  # Log SQL queries in debug mode
            connect_args={
                "connect_timeout": 10,
                "options": "-c timezone=utc"
            }
        )
        
        # Test connection
        with _engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        logger.info("Database engine created successfully")
        return _engine
        
    except OperationalError as e:
        error_msg = str(e)
        if "Connection refused" in error_msg or "localhost" in error_msg:
            raise ConnectionError(
                f"Failed to connect to database. "
                f"DATABASE_URL might be incorrect or pointing to localhost. "
                f"Current DATABASE_URL: {database_url[:50] if database_url else 'None'}...\n"
                f"Original error: {error_msg}"
            ) from e
        raise ConnectionError(f"Database connection failed: {error_msg}") from e


def get_db_session() -> Session:
    """
    Get a database session from the session factory.
    
    Returns:
        SQLAlchemy Session instance
        
    Note:
        Remember to close the session after use:
        session.close()
        
        Or use as context manager:
        with get_db_session() as session:
            # use session
    """
    global _SessionLocal
    
    if _SessionLocal is None:
        engine = get_db_engine()
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine
        )
    
    return _SessionLocal()


def close_db_engine() -> None:
    """Close the database engine and cleanup resources."""
    global _engine, _SessionLocal
    
    if _engine is not None:
        _engine.dispose()
        _engine = None
        _SessionLocal = None
        logger.info("Database engine closed")


# Convenience function for backward compatibility
def get_engine() -> Engine:
    """Alias for get_db_engine() for backward compatibility."""
    return get_db_engine()
