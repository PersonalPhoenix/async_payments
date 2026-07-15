from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.ports.uow import UnitOfWork


class SqlAlchemyUnitOfWork(UnitOfWork):
    """Implements UnitOfWork using SQLAlchemy AsyncSession."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()
