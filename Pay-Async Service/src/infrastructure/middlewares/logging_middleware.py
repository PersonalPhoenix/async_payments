import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("api.middleware")

class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log every incoming HTTP request and outgoing HTTP response."""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        method = request.method
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"

        logger.info(f"Incoming request: {method} {path} from {client_ip}")

        try:
            response = await call_next(request)
            process_time = (time.perf_counter() - start_time) * 1000
            logger.info(
                f"Request completed: {method} {path} - Status: {response.status_code} - "
                f"Duration: {process_time:.2f}ms"
            )
            return response
        except Exception as e:
            process_time = (time.perf_counter() - start_time) * 1000
            logger.exception(
                f"Request failed: {method} {path} - Error: {str(e)} - "
                f"Duration: {process_time:.2f}ms"
            )
            raise
