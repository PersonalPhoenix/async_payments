# src/domain/ports/repositories.py
from typing import Protocol
from uuid import UUID
from src.domain.entities.payment_entities import Payment


class PaymentRepository(Protocol):
    """Port for payment."""

    def get(self, payment_id: UUID) -> Payment:
        ...

    def save(self, payment: Payment) -> None:
        ...
