from uuid import uuid4
from decimal import Decimal
import pytest
from unittest.mock import MagicMock, AsyncMock

from src.domain.ports.payment import PaymentRepository
from src.domain.ports.outbox import OutboxRepository
from src.domain.ports.uow import UnitOfWork
from src.domain.ports.payment_gateway import PaymentGateway
from src.domain.ports.webhook_sender import WebhookSender


class MockPaymentRepository(MagicMock, PaymentRepository):
    get: AsyncMock
    save: AsyncMock
    get_by_idempotency_key: AsyncMock


class MockOutboxRepository(MagicMock, OutboxRepository):
    save: AsyncMock
    get_pending: AsyncMock


class MockUnitOfWork(MagicMock, UnitOfWork):
    commit: AsyncMock
    rollback: AsyncMock


class MockPaymentGateway(MagicMock, PaymentGateway):
    charge: AsyncMock


class MockWebhookSender(MagicMock, WebhookSender):
    send: AsyncMock


@pytest.fixture
def mock_payment_repository(mocker) -> MockPaymentRepository:
    """Strictly typed mock for PaymentRepository port."""
    repo = mocker.MagicMock(spec=MockPaymentRepository)
    repo.get = mocker.AsyncMock()
    repo.save = mocker.AsyncMock()
    repo.get_by_idempotency_key = mocker.AsyncMock()
    return repo


@pytest.fixture
def mock_outbox_repository(mocker) -> MockOutboxRepository:
    """Strictly typed mock for OutboxRepository port."""
    repo = mocker.MagicMock(spec=MockOutboxRepository)
    repo.save = mocker.AsyncMock()
    repo.get_pending = mocker.AsyncMock()
    return repo


@pytest.fixture
def mock_uow(mocker) -> MockUnitOfWork:
    """Strictly typed mock for UnitOfWork port."""
    uow = mocker.MagicMock(spec=MockUnitOfWork)
    uow.commit = mocker.AsyncMock()
    uow.rollback = mocker.AsyncMock()
    # If entering via async context manager (async with uow):
    uow.__aenter__ = mocker.AsyncMock(return_value=uow)
    uow.__aexit__ = mocker.AsyncMock(return_value=None)
    return uow


@pytest.fixture
def mock_payment_gateway(mocker) -> MockPaymentGateway:
    """Strictly typed mock for PaymentGateway port."""
    gateway = mocker.MagicMock(spec=MockPaymentGateway)
    gateway.charge = mocker.AsyncMock()
    return gateway


@pytest.fixture
def mock_webhook_sender(mocker) -> MockWebhookSender:
    """Strictly typed mock for WebhookSender port."""
    sender = mocker.MagicMock(spec=MockWebhookSender)
    sender.send = mocker.AsyncMock()
    return sender
