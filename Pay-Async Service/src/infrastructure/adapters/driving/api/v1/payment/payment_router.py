import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dto.payment_dto import CreatePaymentDTO
from src.infrastructure.adapters.driving.api.dependencies.api_key import verify_api_key
from src.infrastructure.adapters.driving.api.dependencies.db import (
    get_create_payment_use_case,
    get_get_payment_use_case,
    get_write_db,
)
from src.infrastructure.adapters.driving.api.v1.payment.schemas import (
    CreatePaymentRequest,
    PaymentResponse,
    PaymentDetailResponse,
)

logger = logging.getLogger("api.payment")

router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
    dependencies=[Depends(verify_api_key)],
)


@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_payment(
    body: CreatePaymentRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key", description="Unique request idempotency key"),
    use_case=Depends(get_create_payment_use_case),
    db: AsyncSession = Depends(get_write_db),
):
    logger.info(f"API: Received request to create payment. Amount: {body.amount} {body.currency}")

    dto = CreatePaymentDTO(
        amount=body.amount,
        currency=body.currency,
        description=body.description,
        idempotency_key=idempotency_key,
        webhook_url=body.webhook_url,
        metadata=body.metadata,
    )

    payment = await use_case.execute(dto)

    logger.info(f"API: Committing transaction for payment: {payment.id}")
    await db.commit()
    logger.info(f"API: Transaction successfully committed. ID: {payment.id}")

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
    logger.info(f"API: Received request to retrieve payment: {payment_id}")
    payment = await use_case.execute(payment_id)
    logger.info(f"API: Successfully retrieved payment: {payment_id}")
    return PaymentDetailResponse(
        id=payment.id,
        amount=payment.amount,
        currency=payment.currency,
        description=payment.description,
        status=payment.status,
        idempotency_key=payment.idempotency_key,
        webhook_url=payment.webhook_url,
        created_at=payment.timestamps.created_at,
        updated_at=payment.timestamps.updated_at,
        metadata=payment.metadata
    )
