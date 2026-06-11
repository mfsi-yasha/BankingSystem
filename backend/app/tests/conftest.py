"""Banking System — Shared Test Fixtures."""

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.fixture(autouse=True)
def _override_settings(monkeypatch):
    """Patch environment variables for testing without real services."""
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("APP_SECRET_KEY", "test_secret_key_that_is_at_least_32_characters_long")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")
    monkeypatch.setenv("POSTGRES_HOST", "localhost")
    monkeypatch.setenv("POSTGRES_PORT", "5432")
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("REDIS_PASSWORD", "test_redis_password")
    monkeypatch.setenv("REDIS_HOST", "localhost")
    monkeypatch.setenv("REDIS_PORT", "6379")
    monkeypatch.setenv("REDIS_DB", "1")
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:3000")
    monkeypatch.setenv("LOG_LEVEL", "warning")


@pytest.fixture
def anyio_backend():
    """Use asyncio as the default backend for pytest-asyncio."""
    return "asyncio"


@pytest.fixture
async def async_client(_override_settings):
    """Provide an async HTTP test client scoped to each test function."""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
