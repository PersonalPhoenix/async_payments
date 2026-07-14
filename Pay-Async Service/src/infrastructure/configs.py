from dataclasses import dataclass


@dataclass(frozen=True)
class PostgresConfig:
    """Database connection configuration."""

    DB_NAME: str
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_ASYNC_ENGINE: str
    DB_SYNC_ENGINE: str
    DB_DEBUG: bool = False

    @property
    def async_uri(self) -> str:
        """For application."""
        return (
            f'postgresql+{self.DB_ASYNC_ENGINE}://{self.DB_USER}:{self.DB_PASSWORD}'
            f'@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
        )

    @property
    def sync_uri(self) -> str:
        """For alembic migrations."""
        return (
            f'postgresql+{self.DB_SYNC_ENGINE}://{self.DB_USER}:{self.DB_PASSWORD}'
            f'@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
        )


def get_postgres_config() -> PostgresConfig:
    """Load configuration from environment variables."""
    import os
    db_debug = os.getenv("DB_DEBUG", "False").lower() == "true"
    db_port = int(os.getenv("DB_PORT", "5432"))
    
    return PostgresConfig(
        DB_NAME=os.getenv("DB_NAME", "payments_db"),
        DB_HOST=os.getenv("DB_HOST", "localhost"),
        DB_PORT=db_port,
        DB_USER=os.getenv("DB_USER", "postgres"),
        DB_PASSWORD=os.getenv("DB_PASSWORD", "postgres"),
        DB_ASYNC_ENGINE=os.getenv("DB_ASYNC_ENGINE", "asyncpg"),
        DB_SYNC_ENGINE=os.getenv("DB_SYNC_ENGINE", "psycopg2"),
        DB_DEBUG=db_debug,
    )

