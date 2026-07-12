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
