from typing import Protocol
from src.domain.enum.payment_enums import PaymentStatusEnum


class PaymentGateway(Protocol):
    """Port for communicating with external payment gateway."""

    async def process_payment(self, amount: float, currency: str) -> PaymentStatusEnum:
        """Send payment to external gateway and get processing result."""
        ...
