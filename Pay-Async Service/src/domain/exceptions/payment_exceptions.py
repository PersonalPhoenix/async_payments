from src.domain.constants.payment_constants import (
    DEFAULT_AMOUNT_ERROR_MESSAGE,
    DEFAULT_DESCRIPTION_ERROR_MESSAGE,
    DEFAULT_DESCRIPTION_MAX_LENGTH_ERROR_MESSAGE,
    DEFAULT_PAYMENT_ALREADY_PROCESSED_ERROR,
    DEFAULT_PAYMENT_STATUS_TRANSITION_ERROR,
    DEFAULT_PAYMENT_API_KEY_ERROR,
)
from src.domain.enum.payment_enums import (
    PaymentStatusEnum,
)


class PaymentError(Exception):
    """Base exception for payment errors"""
    pass

class AmountError(PaymentError):
    """Base exception for amount errors."""

    def __init__(self, message: str = DEFAULT_AMOUNT_ERROR_MESSAGE) -> None:
        super().__init__(message)


class InvalidAmountError(AmountError):
    pass


class PaymentStatusTransitionError(PaymentError):
    """Raised when payment status transition is invalid."""

    def __init__(
            self,
            current_status: PaymentStatusEnum,
            target_status: PaymentStatusEnum,
            message: str | None = None,
    ) -> None:
        self.current_status = current_status
        self.target_status = target_status
        if message is None:
            message = DEFAULT_PAYMENT_STATUS_TRANSITION_ERROR.format(
                current_status=current_status.value,
                target_status=target_status.value,

            )
        super().__init__(message)


class PaymentAlreadyProcessedError(PaymentStatusTransitionError):
    """Raised when trying to modify already processed payment."""

    def __init__(self, current_status: PaymentStatusEnum) -> None:
        message = DEFAULT_PAYMENT_ALREADY_PROCESSED_ERROR.format(
            current_status=current_status.value,
        )
        super().__init__(
            current_status=current_status,
            target_status=PaymentStatusEnum.SUCCEEDED,
            message=message,
        )


class DescriptionError(PaymentError):
    """Base exception for description errors."""

    def __init__(self, message: str = DEFAULT_DESCRIPTION_ERROR_MESSAGE) -> None:
        super().__init__(message)


class DescriptionEmptyError(DescriptionError):
    pass


class DescriptionMaxLengthError(DescriptionError):
    def __init__(self, message: str = DEFAULT_DESCRIPTION_MAX_LENGTH_ERROR_MESSAGE) -> None:
        super().__init__(message)


class PaymentNotFoundError(PaymentError):

    def __init__(self, payment_id: any) -> None:
        self.payment_id = payment_id
        super().__init__(f"Payment with ID {payment_id} not found")
