from datetime import datetime
from typing import Protocol


class Clock(Protocol):
    """Port for accessing the current time, enabling time source substitution."""

    def now(self) -> datetime:
        ...
