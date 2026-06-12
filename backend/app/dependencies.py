"""Banking System — Dependency Injection."""

from collections.abc import AsyncGenerator
from typing import Any

from app.config.settings import Settings, get_settings as _get_settings


async def get_settings() -> Settings:
    """Inject the application settings into any route or dependency."""
    return _get_settings()


from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Inject a database session."""
    async for session in get_db_session():
        yield session


async def get_redis() -> AsyncGenerator[Any, None]:
    """Inject a Redis client."""
    # TODO
    yield None
