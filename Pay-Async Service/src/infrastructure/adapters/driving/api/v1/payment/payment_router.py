from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dto.payment_dto import CreatePaymentDTO
from src.infrastructure.adapters.driving.api.dependencies.api_key import verify_api_key
from src.infrastructure.adapters.driving.api.dependencies.db import (
    get_create_payment_use_case,
    get_get_payment_use_case,
    get_db,
)
from src.infrastructure.adapters.driving.api.v1.payment.schemas import (
    CreatePaymentRequest,
    PaymentResponse,
    PaymentDetailResponse,
)

router = APIRouter(
    prefix="payments",
    tags=["Payments"],
    dependencies=[Depends(verify_api_key)],
)


@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_payment(
    body: CreatePaymentRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key", description="Unique request idempotency key"),
    use_case=Depends(get_create_payment_use_case),
    db: AsyncSession = Depends(get_db),
):
    dto = CreatePaymentDTO(
        amount=body.amount,
        currency=body.currency,
        description=body.description,
        idempotency_key=idempotency_key,
        webhook_url=body.webhook_url,
        metadata=body.metadata,
    )

    payment = await use_case.execute(dto)

    await db.commit()

    return PaymentResponse(
        payment_id=payment.id,
        status=payment.status,
        created_at=payment.timestamps.created_at,
    )


@router.get("/{payment_id}", response_model=PaymentDetailResponse)
async def get_payment(
    payment_id: UUID,
    use_case=Depends(get_get_payment_use_case),
):
    payment = await use_case.execute(payment_id)
    return PaymentDetailResponse.model_validate(payment)
