import os
from fastapi import Security
from fastapi.security import APIKeyHeader

from src.domain.exceptions.auth_exceptions import ApiKeyError

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=True)


async def verify_api_key(api_key: str = Security(API_KEY_HEADER)) -> str:
    """Verifies that the provided API key matches the static key configured in the system."""
    expected_key = os.getenv("API_STATIC_KEY", "super-secret-api-key")

    if api_key != expected_key:
        raise ApiKeyError("Invalid or missing API Key")

    return api_key
