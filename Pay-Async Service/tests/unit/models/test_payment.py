import pytest
from datetime import timedelta
from decimal import Decimal

from src.domain.constants.payment_constants import (
    INVALID_DESCRIPTION_LENGTH,
    MAX_DESCRIPTION_LENGTH,
)

from src.domain.enum.payment_enums import PaymentStatusEnum
from src.domain.exceptions.payment_exceptions import (
    InvalidAmountError,
    DescriptionEmptyError,
    DescriptionMaxLengthError,
    PaymentAlreadyProcessedError,
    PaymentStatusTransitionError,
)
from tests.unit.payment_factory import PaymentFactory


class TestPayment:
    @staticmethod
    @pytest.mark.parametrize("invalid_amount", [Decimal("0.00"), Decimal("-1.50"), Decimal("-100")])
    def test_create_invalid_amount_payment(fake_clock, invalid_amount):
        with pytest.raises(InvalidAmountError):
            PaymentFactory(clock=fake_clock, amount=invalid_amount)

    @staticmethod
    def test_create_invalid_empty_description_payment(fake_clock):
        with pytest.raises(DescriptionEmptyError):
            PaymentFactory(clock=fake_clock, description="a" * INVALID_DESCRIPTION_LENGTH)

    @staticmethod
    def test_create_invalid_long_description_payment(fake_clock):
        with pytest.raises(DescriptionMaxLengthError):
            PaymentFactory(clock=fake_clock, description="a" * (MAX_DESCRIPTION_LENGTH + 1))

    @staticmethod
    def test_mark_succeeded_transitions_pending_to_succeeded(fake_clock):
        payment = PaymentFactory(clock=fake_clock)

        new_time = fake_clock.now() + timedelta(minutes=15)
        fake_clock._time = new_time
        payment.mark_succeeded(clock=fake_clock)

        assert payment.status == PaymentStatusEnum.SUCCEEDED
        assert payment.timestamps.updated_at == new_time

    @staticmethod
    def test_mark_failed_transitions_pending_to_failed(fake_clock):
        payment = PaymentFactory(clock=fake_clock)

        payment.mark_failed(clock=fake_clock)
        assert payment.status == PaymentStatusEnum.FAILED
        assert payment.timestamps.updated_at == fake_clock.now()

    @staticmethod
    def test_mark_succeeded_fails_if_already_succeeded(fake_clock):
        payment = PaymentFactory(clock=fake_clock, status=PaymentStatusEnum.SUCCEEDED)

        with pytest.raises(PaymentAlreadyProcessedError):
            payment.mark_succeeded(clock=fake_clock)

    @staticmethod
    def test_mark_failed_fails_if_already_succeeded(fake_clock):
        payment = PaymentFactory(clock=fake_clock, status=PaymentStatusEnum.SUCCEEDED)

        with pytest.raises(PaymentStatusTransitionError):
            payment.mark_failed(clock=fake_clock)
