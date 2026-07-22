from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import select

from src.domain.entities.payment_entities import Payment
from src.domain.ports.payment import PaymentRepository
from src.domain.value_objects.timestamps import Timestamps
from src.infrastructure.adapters.driven.persistence.models import PaymentModel


class SqlAlchemyPaymentRepository(PaymentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, payment_id: UUID) -> Payment | None:
        model: PaymentModel | None = await self._session.get(PaymentModel, payment_id)
        if not model:
            return None

        return _to_domain(model)

    async def save(self, payment: Payment) -> None:
        model = _to_model(payment)
        await self._session.merge(model)

    async def get_by_idempotency_key(self, idempotency_key: str) -> Payment | None:
        statement = select(PaymentModel).where(PaymentModel.idempotency_key == idempotency_key)

        result = await self._session.execute(statement)

        model = result.scalar_one_or_none()
        if not model:
            return None

        return _to_domain(model)


def _to_domain(model: PaymentModel) -> Payment:
    return Payment(
        id=model.id,
        amount=model.amount,
        currency=model.currency,
        description=model.description,
        status=model.status,
        idempotency_key=model.idempotency_key,
        webhook_url=model.webhook_url,
        timestamps=Timestamps(
            created_at=model.created_at,
            updated_at=model.updated_at
        ),
        metadata=model.payment_metadata
    )


def _to_model(entity: Payment) -> PaymentModel:
    return PaymentModel(
        id=entity.id,
        amount=entity.amount,
        currency=entity.currency,
        description=entity.description,
        status=entity.status,
        idempotency_key=entity.idempotency_key,
        webhook_url=entity.webhook_url,
        created_at=entity.timestamps.created_at,
        updated_at=entity.timestamps.updated_at,
        payment_metadata=entity.metadata
    )
