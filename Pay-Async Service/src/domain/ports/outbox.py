from typing import Any, Protocol


class DomainEvent(Protocol):
    """Base interface for all domain events."""

    @property
    def event_type(self) -> str:
        """Name of the event or destination queue/topic."""
        ...

    def to_dict(self) -> dict[str, Any]:
        """Serialize event data into a JSON-compatible dictionary."""
        ...


class OutboxRepository(Protocol):
    """Port for storing outbox events."""

    async def save(self, event: DomainEvent) -> None:
        ...
