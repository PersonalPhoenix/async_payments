from uuid import UUID, uuid4

from src.application.dto.payment_dto import CreatePaymentDTO
from src.domain.entities.payment_entities import Payment
from src.domain.enum.payment_enums import PaymentStatusEnum
from src.domain.ports.clock import Clock
from src.domain.ports.payment import PaymentRepository
from src.domain.value_objects.timestamps import Timestamps


class CreatePaymentUseCase:
    """Create new payment."""

    def __init__(self, repo: PaymentRepository, clock: Clock) -> None:
        self._repo = repo
        self._clock = clock

    def execute(self, dto: CreatePaymentDTO) -> Payment:
        payment = Payment(
            id=uuid4(),
            amount=dto.amount,
            currency=dto.currency,
            description=dto.description,
            metadata=dto.metadata or {},
            status=PaymentStatusEnum.PENDING,
            idempotency_key=dto.idempotency_key,  # Добавить
            webhook_url=dto.webhook_url,
            timestamps=Timestamps.create(clock=self._clock),
        )
        self._repo.save(payment=payment)
        return payment


class GetPaymentUseCase:
    """Retrieves a payment by ID."""

    def __init__(self, repo: PaymentRepository) -> None:
        self._repo = repo

    def execute(self, payment_id: UUID) -> Payment:
        return self._repo.get(payment_id=payment_id)
