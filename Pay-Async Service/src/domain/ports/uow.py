from typing import Protocol


class UnitOfWork(Protocol):
    """Port for managing transactional unit of work."""

    async def commit(self) -> None:
        """Commit the current transaction."""
        ...

    async def rollback(self) -> None:
        """Rollback the current transaction."""
        ...
