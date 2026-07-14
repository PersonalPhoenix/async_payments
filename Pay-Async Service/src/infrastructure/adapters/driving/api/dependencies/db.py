from collections.abc import AsyncIterator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.application.use_cases.payment_use_cases import CreatePaymentUseCase, GetPaymentUseCase
from src.domain.ports.payment import PaymentRepository
from src.domain.ports.outbox import OutboxRepository
from src.infrastructure.configs import get_postgres_config
from src.infrastructure.adapters.driven.clock.system_clock import SystemClock
from src.infrastructure.adapters.driven.persistence.sqlalchemy_payment_repo import SqlAlchemyPaymentRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_outbox_repo import SqlAlchemyOutboxRepository

config = get_postgres_config()

engine = create_async_engine(config.async_uri, echo=config.DB_DEBUG)
async_session_maker = async_sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

async def get_db() -> AsyncIterator[AsyncSession]:
    async with async_session_maker() as session:
        yield session


# Repository dependencies
def get_payment_repository(session: AsyncSession = Depends(get_db)) -> SqlAlchemyPaymentRepository:
    return SqlAlchemyPaymentRepository(session)


def get_outbox_repository(session: AsyncSession = Depends(get_db)) -> SqlAlchemyOutboxRepository:
    return SqlAlchemyOutboxRepository(session)


# Use Case dependencies
def get_create_payment_use_case(
    repo: PaymentRepository = Depends(get_payment_repository),
    outbox_repo: OutboxRepository = Depends(get_outbox_repository),
) -> CreatePaymentUseCase:
    return CreatePaymentUseCase(repo=repo, outbox_repo=outbox_repo, clock=SystemClock())


def get_get_payment_use_case(
    repo: PaymentRepository = Depends(get_payment_repository),
) -> GetPaymentUseCase:
    return GetPaymentUseCase(repo=repo)
