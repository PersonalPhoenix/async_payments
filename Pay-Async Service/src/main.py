import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.domain.exceptions.auth_exceptions import ApiKeyError
from src.domain.exceptions.payment_exceptions import PaymentError
from src.application.exceptions.payment_exceptions import PaymentNotFoundError
from src.infrastructure.adapters.driving.api.api_router import router as api_router
from src.infrastructure.logging_config import setup_logging
from src.infrastructure.middlewares.logging_middleware import LoggingMiddleware
from src.infrastructure.outbox_publisher import start_outbox_publisher, broker

# Initialize logging configuration
setup_logging()

logger = logging.getLogger("api.main")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Connect and start FastStream broker
    logger.info("Main: Connecting to RabbitMQ broker...")
    await broker.start()
    
    # Start background Outbox publisher
    outbox_task = asyncio.create_task(start_outbox_publisher())
    
    yield
    
    # Cleanup tasks on shutdown
    logger.info("Main: Shutting down Outbox Publisher and RabbitMQ connection...")
    outbox_task.cancel()
    try:
        await outbox_task
    except asyncio.CancelledError:
        pass
    await broker.close()
    logger.info("Main: Shutdown completed successfully.")


app = FastAPI(
    title="Async Payment Processing Service",
    description="Microservice for asynchronous payment processing.",
    version="1.0.0",
    lifespan=lifespan,
)

# Apply logging middleware to capture request/response metrics
app.add_middleware(LoggingMiddleware)


# Global handler for payment not found errors
@app.exception_handler(PaymentNotFoundError)
async def payment_not_found_exception_handler(_: Request, exc: PaymentNotFoundError):
    logger.warning(f"Payment not found: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "status": "error",
            "code": "NOT_FOUND",
            "message": str(exc),
        },
    )


# Global handler for authentication errors
@app.exception_handler(ApiKeyError)
async def api_key_exception_handler(_: Request, exc: ApiKeyError):
    logger.warning(f"Authentication failed: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "status": "error",
            "code": "UNAUTHORIZED",
            "message": str(exc),
        },
    )


# Global handler for domain payment business errors
@app.exception_handler(PaymentError)
async def payment_exception_handler(_: Request, exc: PaymentError):
    logger.warning(f"Business logic error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "status": "error",
            "code": "BAD_REQUEST",
            "message": str(exc),
        },
    )


# Global handler for unhandled internal exceptions
@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception):
    logger.exception(f"An unhandled system error occurred: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status": "error",
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred. Please try again later.",
        },
    )


# Include the main API router
app.include_router(api_router)
