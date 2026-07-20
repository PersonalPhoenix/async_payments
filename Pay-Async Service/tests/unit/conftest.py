from uuid import uuid4

from decimal import Decimal
import pytest
from unittest.mock import MagicMock

from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum
from src.domain.ports.payment import PaymentRepository
from src.domain.ports.outbox import OutboxRepository
from src.domain.ports.uow import UnitOfWork
from src.domain.ports.payment_gateway import PaymentGateway
from src.domain.ports.webhook_sender import WebhookSender
from src.domain.value_objects.timestamps import Timestamps


@pytest.fixture
def mock_payment_repository(mocker) -> MagicMock:
    """Mock for PaymentRepository port."""
    repo = mocker.MagicMock(spec=PaymentRepository)
    repo.get = mocker.AsyncMock()
    repo.save = mocker.AsyncMock()
    repo.get_by_idempotency_key = mocker.AsyncMock()
    return repo


@pytest.fixture
def mock_outbox_repository(mocker) -> MagicMock:
    """Mock for OutboxRepository port."""
    repo = mocker.MagicMock(spec=OutboxRepository)
    repo.save = mocker.AsyncMock()
    repo.get_pending = mocker.AsyncMock()
    return repo


@pytest.fixture
def mock_uow(mocker) -> MagicMock:
    """Mock for UnitOfWork port."""
    uow = mocker.MagicMock(spec=UnitOfWork)
    uow.commit = mocker.AsyncMock()
    uow.rollback = mocker.AsyncMock()
    # If entering via async context manager (async with uow):
    uow.__aenter__ = mocker.AsyncMock(return_value=uow)
    uow.__aexit__ = mocker.AsyncMock(return_value=None)
    return uow


@pytest.fixture
def mock_payment_gateway(mocker) -> MagicMock:
    """Mock for PaymentGateway port."""
    gateway = mocker.MagicMock(spec=PaymentGateway)
    gateway.charge = mocker.AsyncMock()
    return gateway


@pytest.fixture
def mock_webhook_sender(mocker) -> MagicMock:
    """Mock for WebhookSender port."""
    sender = mocker.MagicMock(spec=WebhookSender)
    sender.send = mocker.AsyncMock()
    return sender