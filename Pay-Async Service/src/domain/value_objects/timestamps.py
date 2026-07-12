from datetime import datetime
from dataclasses import dataclass

from src.domain.ports.clock import Clock


@dataclass(frozen=True)
class Timestamps:
    """Immutable value object representing entity creation and last modification times."""

    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(cls, clock: Clock) -> "Timestamps":
        """Create a new instance with equal creation and update times."""
        now = clock.now()
        return cls(created_at=now, updated_at=now)

    def with_update(self, clock: Clock) -> "Timestamps":
        """Return a new instance with an updated modification time."""
        return Timestamps(
            created_at=self.created_at,
            updated_at=clock.now(),
        )
