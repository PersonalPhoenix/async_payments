from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    """Application configuration."""

    # Database connection parameters
    DB_NAME: str
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_ADMIN_USER: str
    DB_ADMIN_PASSWORD: str
    DB_READ_TIMEOUT: float
    DB_WRITE_TIMEOUT: float
    DB_ASYNC_ENGINE: str
    DB_SYNC_ENGINE: str

    # Security settings
    API_STATIC_KEY: str

    # Log level configuration
    LOG_LEVEL: str

    # Message broker settings
    RABBITMQ_URL: str
    DB_DEBUG: bool = False

    @property
    def async_uri(self) -> str:
        """For application (limited service user)."""
        return (
            f'postgresql+{self.DB_ASYNC_ENGINE}://{self.DB_USER}:{self.DB_PASSWORD}'
            f'@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
        )

    @property
    def admin_async_uri(self) -> str:
        """For running migrations (admin user)."""
        return (
            f'postgresql+{self.DB_ASYNC_ENGINE}://{self.DB_ADMIN_USER}:{self.DB_ADMIN_PASSWORD}'
            f'@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
        )

    @property
    def sync_uri(self) -> str:
        """For alembic migrations (admin user)."""
        return (
            f'postgresql+{self.DB_SYNC_ENGINE}://{self.DB_ADMIN_USER}:{self.DB_ADMIN_PASSWORD}'
            f'@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
        )


def get_app_config() -> AppConfig:
    """Load configuration from environment variables."""
    db_debug = os.getenv("DB_DEBUG", "False").lower() == "true"
    db_port = int(os.getenv("DB_PORT", "5432"))
    db_read_timeout = float(os.getenv("DB_READ_TIMEOUT", "5.0"))
    db_write_timeout = float(os.getenv("DB_WRITE_TIMEOUT", "10.0"))
    
    return AppConfig(
        DB_NAME=os.getenv("DB_NAME", "payments_db"),
        DB_HOST=os.getenv("DB_HOST", "localhost"),
        DB_PORT=db_port,
        DB_USER=os.getenv("DB_USER", "payments_service"),
        DB_PASSWORD=os.getenv("DB_PASSWORD", "service_password"),
        DB_ADMIN_USER=os.getenv("DB_ADMIN_USER", "payments_admin"),
        DB_ADMIN_PASSWORD=os.getenv("DB_ADMIN_PASSWORD", "admin_password"),
        DB_READ_TIMEOUT=db_read_timeout,
        DB_WRITE_TIMEOUT=db_write_timeout,
        DB_ASYNC_ENGINE=os.getenv("DB_ASYNC_ENGINE", "asyncpg"),
        DB_SYNC_ENGINE=os.getenv("DB_SYNC_ENGINE", "psycopg2"),
        DB_DEBUG=db_debug,
        API_STATIC_KEY=os.getenv("API_STATIC_KEY", "super-secret-api-key"),
        LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
        RABBITMQ_URL=os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/"),
    )
