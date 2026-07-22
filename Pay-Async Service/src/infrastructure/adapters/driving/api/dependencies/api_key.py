from fastapi import Security
from fastapi.security import APIKeyHeader

from src.domain.exceptions.auth_exceptions import ApiKeyError
from src.infrastructure.configs import get_app_config

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=True)
config = get_app_config()


async def verify_api_key(api_key: str = Security(API_KEY_HEADER)) -> str:
    """Verifies that the provided API key matches the static key configured in the system."""
    expected_key = config.API_STATIC_KEY

    if api_key != expected_key:
        raise ApiKeyError("Invalid or missing API Key")

    return api_key
