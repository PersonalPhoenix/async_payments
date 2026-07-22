from uuid import uuid4
from decimal import Decimal
import factory

from src.domain.entities.payment_entities import Payment
from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum
from src.domain.value_objects.timestamps import Timestamps


class PaymentFactory(factory.Factory):
    class Meta:
        model = Payment

    def __new__(cls, *args, **kwargs) -> Payment:
        return super().__new__(cls)

    class Params:
        clock = None

    id = factory.LazyFunction(uuid4)
    amount = Decimal("100.00")
    currency = CurrencyEnum.USD
    description = "Valid payment description"
    status = PaymentStatusEnum.PENDING
    idempotency_key = "unique-idempotency-key"
    webhook_url = "https://example.com/callback"
    timestamps = factory.LazyAttribute(
        lambda obj: Timestamps.create(clock=obj.clock) if obj.clock else None
    )
    metadata = factory.LazyFunction(lambda: {"test": "data"})
