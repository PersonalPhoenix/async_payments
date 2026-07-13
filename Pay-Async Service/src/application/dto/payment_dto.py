from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Optional

from src.domain.enum.payment_enums import CurrencyEnum


@dataclass(frozen=True)
class CreatePaymentDTO:
    """Input data for creating a payment."""

    amount: Decimal
    currency: CurrencyEnum
    description: str
    idempotency_key: str
    webhook_url: str
    metadata: Optional[dict[str, Any]] = field(default_factory=dict)

