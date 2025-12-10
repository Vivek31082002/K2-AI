"""
API Configuration - Now uses unified core config.

This module is kept for backward compatibility.
New code should import from backend.core.config instead.
"""

from backend.core.config import settings

__all__ = ["settings"]
