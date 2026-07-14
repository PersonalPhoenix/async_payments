from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.enum.outbox_enums import OutboxStatusEnum

current_time = datetime.now(timezone.utc)


@dataclass
class OutboxEvent:
    event_type: str
    payload: dict
    id: UUID = field(default_factory=uuid4)
    status: OutboxStatusEnum = OutboxStatusEnum.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
