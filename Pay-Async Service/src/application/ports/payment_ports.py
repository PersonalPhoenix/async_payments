from typing import Protocol
from uuid import UUID

from src.domain.entities.payment_entities import Payment
from src.application.dto.payment_dto import CreatePaymentDTO


class CreatePaymentPort(Protocol):
    """Driving port for creating a new payment."""

    def execute(self, dto: CreatePaymentDTO) -> Payment:
        ...


class GetPaymentPort(Protocol):
    """Driving port for retrieving a payment by its identifier."""

    def execute(self, payment_id: UUID) -> Payment:
        ...
