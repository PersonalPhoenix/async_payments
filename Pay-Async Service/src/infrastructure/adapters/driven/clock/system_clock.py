from datetime import datetime


class SystemClock:
    """Adapter returning the real system time."""

    def now(self) -> datetime:
        return datetime.now()
