from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.domain.exceptions.auth_exceptions import ApiKeyError
from src.domain.exceptions.payment_exceptions import PaymentError, PaymentNotFoundError
from src.infrastructure.adapters.driving.api.api_router import router as api_router

app = FastAPI(
    title="Async Payment Processing Service",
    description="Microservice for asynchronous payment processing.",
    version="1.0.0",
)


# Global handler for payment not found errors
@app.exception_handler(PaymentNotFoundError)
async def payment_not_found_exception_handler(_: Request, exc: PaymentNotFoundError):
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
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "status": "error",
            "code": "BAD_REQUEST",
            "message": str(exc),
        },
    )


# Include the main API router
app.include_router(api_router)
