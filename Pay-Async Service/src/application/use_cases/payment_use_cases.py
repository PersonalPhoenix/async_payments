import logging
from uuid import UUID, uuid4

from src.application.dto.payment_dto import CreatePaymentDTO
from src.domain.entities.payment_entities import Payment
from src.domain.events.payment_events import PaymentCreatedEvent
from src.domain.enum.payment_enums import PaymentStatusEnum
from src.domain.ports.clock import Clock
from src.domain.ports.payment import PaymentRepository
from src.domain.ports.outbox import OutboxRepository
from src.domain.value_objects.timestamps import Timestamps
from src.domain.exceptions.payment_exceptions import PaymentNotFoundError, PaymentError

logger = logging.getLogger("application.payment")


class CreatePaymentUseCase:
    """Create new payment."""

    def __init__(self, repo: PaymentRepository, outbox_repo: OutboxRepository, clock: Clock) -> None:
        self._repo = repo
        self._outbox_repo = outbox_repo
        self._clock = clock

    async def execute(self, dto: CreatePaymentDTO) -> Payment:
        logger.info(f"Processing payment creation. Idempotency key: {dto.idempotency_key}")
        
        existing_payment = await self._repo.get_by_idempotency_key(idempotency_key=dto.idempotency_key)
        if existing_payment:
            logger.warning(
                f"Idempotency key hit! Payment with key '{dto.idempotency_key}' already exists. "
                f"Returning existing payment ID: {existing_payment.id}"
            )
            return existing_payment

        payment = Payment(
            id=uuid4(),
            amount=dto.amount,
            currency=dto.currency,
            description=dto.description,
            status=PaymentStatusEnum.PENDING,
            idempotency_key=dto.idempotency_key,
            webhook_url=dto.webhook_url,
            timestamps=Timestamps.create(clock=self._clock),
            metadata=dto.metadata or {},
        )
        logger.info(f"Saving new payment entity: ID={payment.id}, amount={payment.amount} {payment.currency}")
        await self._repo.save(payment=payment)

        event = PaymentCreatedEvent(
            payment_id=payment.id,
            amount=payment.amount,
            currency=payment.currency.value,
            description=payment.description,
            webhook_url=payment.webhook_url,
            metadata=payment.metadata,
        )
        logger.info(f"Creating outbox event for payment ID: {payment.id}")
        await self._outbox_repo.save(event=event)

        logger.info(f"Payment processing completed successfully. ID: {payment.id}")
        return payment


class GetPaymentUseCase:
    """Retrieves a payment by ID."""

    def __init__(self, repo: PaymentRepository) -> None:
        self._repo = repo

    async def execute(self, payment_id: UUID) -> Payment:
        logger.info(f"Retrieving payment details for ID: {payment_id}")
        
        payment = await self._repo.get(payment_id=payment_id)
        if not payment:
            logger.warning(f"Payment retrieve failed. ID not found: {payment_id}")
            raise PaymentNotFoundError(payment_id)
            
        logger.info(f"Payment details successfully retrieved for ID: {payment_id}")
        return payment
