"""Banking System — Dependency Injection."""

from collections.abc import AsyncGenerator
from typing import Any

from app.config.settings import Settings, get_settings as _get_settings


async def get_settings() -> Settings:
    """Inject the application settings into any route or dependency."""
    return _get_settings()


async def get_db() -> AsyncGenerator[Any, None]:
    """Inject a database session."""
    # TODO
    yield None


async def get_redis() -> AsyncGenerator[Any, None]:
    """Inject a Redis client."""
    # TODO
    yield None
