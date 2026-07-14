from typing import Protocol
from uuid import UUID
from src.domain.entities.payment_entities import Payment


class PaymentRepository(Protocol):
    """Port for payment."""

    async def get(self, payment_id: UUID) -> Payment | None:
        ...

    async def save(self, payment: Payment) -> None:
        ...

    async def get_by_idempotency_key(self, idempotency_key: str) -> Payment | None:
        ...
