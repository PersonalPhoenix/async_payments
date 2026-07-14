from enum import Enum


class OutboxStatusEnum(Enum):
    """Outbox lifecycle states."""

    PENDING = 'pending'
    PROCESSED = 'processed'
    FAILED = 'failed'
