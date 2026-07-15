from collections.abc import AsyncIterator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.application.use_cases.payment_use_cases import CreatePaymentUseCase, GetPaymentUseCase, ProcessPaymentUseCase
from src.domain.ports.payment import PaymentRepository
from src.domain.ports.outbox import OutboxRepository
from src.domain.ports.uow import UnitOfWork
from src.domain.ports.payment_gateway import PaymentGateway
from src.domain.ports.webhook_sender import WebhookSender
from src.infrastructure.configs import get_app_config
from src.infrastructure.adapters.driven.clock.system_clock import SystemClock
from src.infrastructure.adapters.driven.persistence.sqlalchemy_payment_repo import SqlAlchemyPaymentRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_outbox_repo import SqlAlchemyOutboxRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_uow import SqlAlchemyUnitOfWork
from src.infrastructure.adapters.driven.gateway.emulator_gateway import EmulatorPaymentGateway
from src.infrastructure.adapters.driven.webhook.http_webhook_sender import HttpWebhookSender

config = get_app_config()

# Read engine
read_engine = create_async_engine(
    config.async_uri,
    echo=config.DB_DEBUG,
    connect_args={'command_timeout': config.DB_READ_TIMEOUT},
    pool_size=10,
    max_overflow=10,
    pool_pre_ping=True,
)

# Write engine
write_engine = create_async_engine(
    config.async_uri,
    echo=config.DB_DEBUG,
    connect_args={'command_timeout': config.DB_WRITE_TIMEOUT},
    pool_size=15,
    max_overflow=15,
    pool_pre_ping=True,
)

read_session_maker = async_sessionmaker(bind=read_engine, autoflush=False, expire_on_commit=False)
write_session_maker = async_sessionmaker(bind=write_engine, autoflush=False, expire_on_commit=False)


async def get_read_db() -> AsyncIterator[AsyncSession]:
    """Provides a read-only database session with a short timeout."""
    async with read_session_maker() as session:
        yield session


async def get_write_db() -> AsyncIterator[AsyncSession]:
    """Provides a database session with write access and a longer timeout."""
    async with write_session_maker() as session:
        yield session


# Repository dependencies
def get_read_payment_repository(session: AsyncSession = Depends(get_read_db)) -> SqlAlchemyPaymentRepository:
    return SqlAlchemyPaymentRepository(session)


def get_write_payment_repository(session: AsyncSession = Depends(get_write_db)) -> SqlAlchemyPaymentRepository:
    return SqlAlchemyPaymentRepository(session)


def get_outbox_repository(session: AsyncSession = Depends(get_write_db)) -> SqlAlchemyOutboxRepository:
    return SqlAlchemyOutboxRepository(session)


# Unit of Work dependency
def get_uow(session: AsyncSession = Depends(get_write_db)) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(session)


# Driven Adapter dependencies
def get_clock() -> SystemClock:
    return SystemClock()


def get_payment_gateway() -> EmulatorPaymentGateway:
    return EmulatorPaymentGateway()


def get_webhook_sender() -> HttpWebhookSender:
    return HttpWebhookSender()


# Use Case dependencies
def get_create_payment_use_case(
    repo: PaymentRepository = Depends(get_write_payment_repository),
    outbox_repo: OutboxRepository = Depends(get_outbox_repository),
    uow: UnitOfWork = Depends(get_uow),
    clock: SystemClock = Depends(get_clock),
) -> CreatePaymentUseCase:
    return CreatePaymentUseCase(repo=repo, outbox_repo=outbox_repo, uow=uow, clock=clock)


def get_get_payment_use_case(
    repo: PaymentRepository = Depends(get_read_payment_repository),
) -> GetPaymentUseCase:
    return GetPaymentUseCase(repo=repo)


def get_process_payment_use_case(
    repo: PaymentRepository = Depends(get_write_payment_repository),
    gateway: PaymentGateway = Depends(get_payment_gateway),
    webhook_sender: WebhookSender = Depends(get_webhook_sender),
    uow: UnitOfWork = Depends(get_uow),
    clock: SystemClock = Depends(get_clock),
) -> ProcessPaymentUseCase:
    return ProcessPaymentUseCase(
        repo=repo,
        gateway=gateway,
        webhook_sender=webhook_sender,
        uow=uow,
        clock=clock,
    )
