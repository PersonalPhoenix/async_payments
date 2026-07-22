import factory
from decimal import Decimal

from src.application.dto.payment_dto import CreatePaymentDTO
from src.domain.enum.payment_enums import CurrencyEnum


class CreatePaymentDTOFactory(factory.Factory):
    class Meta:
        model = CreatePaymentDTO

    def __new__(cls, *args, **kwargs) -> CreatePaymentDTO:
        return super().__new__(cls)

    amount = Decimal("100.00")
    currency = CurrencyEnum.USD
    description = "Valid payment description"
    idempotency_key = factory.Sequence(lambda n: f"idempotency-key-{n}")
    webhook_url = "https://example.com/callback"
    metadata = factory.LazyFunction(lambda: {"test": "data"})
