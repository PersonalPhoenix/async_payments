from datetime import datetime


class FakeClock:
    """Stub returning a fixed time, used in tests for deterministic assertions."""

    def __init__(self, fixed_time: datetime):
        self._time = fixed_time

    def now(self) -> datetime:
        return self._time
