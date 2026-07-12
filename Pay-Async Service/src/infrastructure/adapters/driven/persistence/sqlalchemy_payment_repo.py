from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities.payment_entities import Payment
from src.domain.ports.payment import PaymentRepository


class SqlAlchemyPaymentRepository(PaymentRepository):
    """Implements the PaymentRepository port using SQLAlchemy."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, payment_id: UUID) -> Payment: ...
    def save(self, payment: Payment) -> None: ...
