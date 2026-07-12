from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Optional

from src.domain.enum.payment_enums import CurrencyEnum


@dataclass(frozen=True)
class CreatePaymentDTO:
    """Input data for creating a payment."""

    amount: Decimal
    currency: CurrencyEnum
    description: str
    metadata: Optional[dict[str, Any]] = {}
