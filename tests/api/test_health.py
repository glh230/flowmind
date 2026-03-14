"""Tests for health check endpoints."""
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_health_endpoint():
    """Health endpoint returns ok."""
    with patch("src.api.database.init_db", new_callable=AsyncMock):
        from src.api.main import app
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "flowmind-api"


@pytest.mark.anyio
async def test_ping_endpoint():
    """Ping returns pong."""
    with patch("src.api.database.init_db", new_callable=AsyncMock):
        from src.api.main import app
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/ping")
    assert resp.status_code == 200
    assert resp.json() == "pong"


@pytest.mark.anyio
async def test_root_endpoint():
    """Root returns service info."""
    with patch("src.api.database.init_db", new_callable=AsyncMock):
        from src.api.main import app
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["service"] == "FlowMind API"
    assert data["version"] == "1.0.0"
