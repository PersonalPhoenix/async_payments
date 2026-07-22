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
from tests.unit.factories.payment_factory import PaymentFactory


class TestPayment:
    @staticmethod
    @pytest.mark.parametrize(
        "override_kwargs, expected_exception",
        [
            ({"amount": Decimal("0.00")}, InvalidAmountError),
            ({"amount": Decimal("-1.50")}, InvalidAmountError),
            ({"amount": Decimal("-100")}, InvalidAmountError),
            ({"description": "a" * INVALID_DESCRIPTION_LENGTH}, DescriptionEmptyError),
            ({"description": "a" * (MAX_DESCRIPTION_LENGTH + 1)}, DescriptionMaxLengthError),
        ],
    )
    def test_create_invalid_payment_validation(fake_clock, override_kwargs, expected_exception):
        with pytest.raises(expected_exception):
            PaymentFactory(clock=fake_clock, **override_kwargs)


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
