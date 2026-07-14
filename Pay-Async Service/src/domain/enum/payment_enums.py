from enum import Enum


class CurrencyEnum(Enum):
    """Supported payment currencies."""

    RUB = 'RUB'
    USD = 'USD'
    EUR = 'EUR'


class PaymentStatusEnum(Enum):
    """Payment lifecycle states."""

    PENDING = 'pending'
    SUCCEEDED = 'succeeded'
    FAILED = 'failed'


class OutboxStatusEnum(Enum):
    """Outbox event delivery states."""

    PENDING = 'pending'
    PROCESSED = 'processed'
    FAILED = 'failed'

