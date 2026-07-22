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


class PaymentEventTypeEnum(str, Enum):
    """Domain event types for payments."""

    PAYMENT_CREATED = "payments.new"




