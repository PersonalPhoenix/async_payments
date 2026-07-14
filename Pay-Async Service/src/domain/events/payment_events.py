from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from uuid import UUID

from src.domain.ports.outbox import DomainEvent


@dataclass(frozen=True)
class PaymentCreatedEvent(DomainEvent):
    """Event triggered when a new payment is created."""

    payment_id: UUID
    amount: Decimal
    currency: str
    description: str
    webhook_url: str
    metadata: dict[str, Any]

    @property
    def event_type(self) -> str:
        return "payments.new"

    def to_dict(self) -> dict[str, Any]:
        return {
            "payment_id": str(self.payment_id),
            "amount": float(self.amount),
            "currency": self.currency,
            "description": self.description,
            "webhook_url": self.webhook_url,
            "metadata": self.metadata,
        }
