from fastapi import APIRouter, Depends

from src.infrastructure.adapters.driving.api.dependencies.api_key import verify_api_key
from src.infrastructure.adapters.driving.api.v1.payment.payment_router import router as payment_router


router = APIRouter(
    prefix='/v1',
    dependencies=[Depends(verify_api_key)],
)

router.include_router(payment_router)
