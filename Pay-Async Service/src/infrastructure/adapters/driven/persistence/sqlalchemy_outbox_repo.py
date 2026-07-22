from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.ports.outbox import DomainEvent, OutboxRepository
from src.domain.enum.outbox_enums import OutboxStatusEnum
from src.infrastructure.adapters.driven.persistence.models import OutboxModel


class SqlAlchemyOutboxRepository(OutboxRepository):
    """Implements the OutboxRepository port using SQLAlchemy AsyncSession."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, event: DomainEvent) -> None:
        model = OutboxModel(
            event_type=event.event_type,
            payload=event.to_dict(),
            status=OutboxStatusEnum.PENDING,
            created_at=datetime.now(timezone.utc),
        )

        self._session.add(model)