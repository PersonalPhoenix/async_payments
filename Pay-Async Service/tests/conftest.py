import asyncio
import os
from datetime import datetime, timezone
import pytest
from fastapi import FastAPI

os.environ["DB_NAME"] = "test_payments_db"
os.environ["API_STATIC_KEY"] = "test-secret-key"
os.environ["RABBITMQ_URL"] = "amqp://guest:guest@localhost:5672/"
os.environ["LOG_LEVEL"] = "WARNING"

from src.main import app as fastapi_app
from tests.fakes.fake_clock import FakeClock


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    policy = asyncio.get_event_loop_policy()
    res = policy.new_event_loop()
    asyncio.set_event_loop(res)
    yield res
    res.close()


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """Fixture to provide the FastAPI application instance."""
    return fastapi_app


@pytest.fixture
def fake_clock() -> FakeClock:
    """Fixture returning a stub clock frozen at a specific datetime."""
    fixed_time = datetime(2026, 7, 20, 12, 0, 0, tzinfo=timezone.utc)
    return FakeClock(fixed_time=fixed_time)


@pytest.fixture
def auth_headers() -> dict[str, str]:
    """Fixture returning the required auth headers to bypass verification."""
    return {"X-API-Key": "test-secret-key"}
