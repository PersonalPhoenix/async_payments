from fastapi import APIRouter

from src.infrastructure.adapters.driving.api.v1.payment.payment_router import router as payment_router


router = APIRouter(
    prefix='/v1',
    tags=['V1'],
)

router.include_router(payment_router)
