from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infrastructure.configs import PostgresConfig


async def get_engine(config: PostgresConfig) -> AsyncIterator[AsyncEngine]:
    """Creates and manages the async database engine lifecycle."""

    engine = create_async_engine(
        config.async_uri,
        echo=config.DB_DEBUG,
        pool_size=15,
        max_overflow=15,
        connect_args={'connect_timeout': 5},
        pool_pre_ping=True,
    )
    yield engine
    await engine.dispose()


async def get_sessionmaker(
    engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    """Creates an async session factory bound to an engine."""

    return async_sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )


async def get_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Provides an async database session per request."""

    async with session_factory() as session:
        yield session
