"""Smoke tests for the root and health endpoints."""

import pytest


@pytest.mark.asyncio
async def test_health_endpoint(async_client):
    """GET /health should return 200 with status=healthy."""
    resp = await async_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_root_endpoint(async_client):
    """GET / should return 200 with service info."""
    resp = await async_client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert "Banking System API" in data["service"]
