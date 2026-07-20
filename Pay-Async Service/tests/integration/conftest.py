from collections.abc import AsyncIterator
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from faststream.rabbit import RabbitBroker, TestRabbitBroker

from src.infrastructure.configs import get_app_config
from src.infrastructure.adapters.driven.persistence.models import Base

import src.infrastructure.adapters.driven.persistence.models  # noqa: F401
from src.infrastructure.adapters.driving.api.dependencies.db import get_read_db, get_write_db
from src.infrastructure.adapters.driven.persistence.sqlalchemy_payment_repo import SqlAlchemyPaymentRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_outbox_repo import SqlAlchemyOutboxRepository
from src.infrastructure.adapters.driven.persistence.sqlalchemy_uow import SqlAlchemyUnitOfWork
from src.infrastructure.outbox_publisher import broker


@pytest.fixture(scope="session")
def engine():
    """Create a session-wide database engine for integration tests."""
    config = get_app_config()

    engine = create_async_engine(
        config.async_uri,
        echo=False,
    )
    yield engine


@pytest.fixture(scope="session", autouse=True)
async def setup_database(engine):
    """Automatically create all tables at start of session and drop at end."""
    async with engine.begin() as conn:  # type: ignore
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:  # type: ignore
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session(engine) -> AsyncIterator[AsyncSession]:
    """Provide a transactional database session for each test."""
    async with engine.connect() as connection:
        transaction = await connection.begin()
        
        async_session = AsyncSession(
            bind=connection,
            expire_on_commit=False,
        )
        
        yield async_session
        
        await async_session.close()
        await transaction.rollback()


@pytest.fixture
def payment_repository(db_session: AsyncSession) -> SqlAlchemyPaymentRepository:
    """Fixture for SqlAlchemyPaymentRepository bound to the test session."""
    return SqlAlchemyPaymentRepository(db_session)


@pytest.fixture
def outbox_repository(db_session: AsyncSession) -> SqlAlchemyOutboxRepository:
    """Fixture for SqlAlchemyOutboxRepository bound to the test session."""
    return SqlAlchemyOutboxRepository(db_session)


@pytest.fixture
def uow(db_session: AsyncSession) -> SqlAlchemyUnitOfWork:
    """Fixture for SqlAlchemyUnitOfWork bound to the test session."""
    return SqlAlchemyUnitOfWork(db_session)


@pytest.fixture
async def test_broker() -> AsyncIterator[RabbitBroker]:
    """Fixture to mock RabbitMQ broker using FastStream TestRabbitBroker."""
    async with TestRabbitBroker(broker) as tb:
        yield tb



@pytest.fixture
async def client(app, db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    """Provide an HTTPX AsyncClient for FastAPI endpoint testing with DB dependency overrides."""
    async def override_get_db() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[get_read_db] = override_get_db
    app.dependency_overrides[get_write_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
