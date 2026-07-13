from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any
from uuid import UUID

from src.domain.constants.payment_constants import (
    UNACCEPTABLE_PRICE,
    INVALID_DESCRIPTION_LENGTH,
    MAX_DESCRIPTION_LENGTH,
)
from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum
from src.domain.exceptions.payment_exceptions import (
    InvalidAmountError,
    DescriptionEmptyError,
    DescriptionMaxLengthError,
    PaymentStatusTransitionError,
    PaymentAlreadyProcessedError,
)
from src.domain.ports.clock import Clock
from src.domain.value_objects.timestamps import Timestamps


@dataclass
class Payment:

    id: UUID
    amount: Decimal
    currency: CurrencyEnum
    description: str
    status: PaymentStatusEnum
    idempotency_key: str
    webhook_url: str
    timestamps: Timestamps

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        self._validate_amount()
        self._validate_description()

    def _validate_amount(self) -> None:
        if self.amount <= UNACCEPTABLE_PRICE:
            raise InvalidAmountError()

    def _validate_description(self) -> None:
        if len(self.description) == INVALID_DESCRIPTION_LENGTH:
            raise DescriptionEmptyError()
        
        if len(self.description) > MAX_DESCRIPTION_LENGTH:
            raise DescriptionMaxLengthError()

    def mark_succeeded(self, clock: Clock) -> None:
        if self.status != PaymentStatusEnum.PENDING:
            raise PaymentAlreadyProcessedError(current_status=self.status)

        self.status = PaymentStatusEnum.SUCCEEDED
        self.timestamps = self.timestamps.with_update(clock=clock)

    def mark_failed(self, clock: Clock) -> None:
        if self.status != PaymentStatusEnum.PENDING:
            raise PaymentStatusTransitionError(
                current_status=self.status,
                target_status=PaymentStatusEnum.FAILED,
            )

        self.status = PaymentStatusEnum.FAILED
        self.timestamps = self.timestamps.with_update(clock=clock)
