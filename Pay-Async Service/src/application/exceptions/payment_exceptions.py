class ApplicationError(Exception):
    """Base exception for all application layer errors."""
    pass


class PaymentNotFoundError(ApplicationError):
    """Raised when a requested payment is not found in the repository."""

    def __init__(self, payment_id: any) -> None:
        self.payment_id = payment_id
        super().__init__(f"Payment with ID {payment_id} not found")
