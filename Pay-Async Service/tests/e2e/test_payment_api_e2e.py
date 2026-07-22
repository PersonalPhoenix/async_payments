from uuid import UUID
from decimal import Decimal
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum
from src.infrastructure.adapters.driven.persistence.models import PaymentModel, OutboxModel


class TestPaymentApiE2E:
    """End-to-End test suite for Payment REST API.

    Verifies full HTTP lifecycle, authentication, database persistence, 
    transactional outbox pattern, and idempotency guarantees.
    """

    @pytest.mark.asyncio
    async def test_full_payment_lifecycle_e2e(
            self,
            client: AsyncClient,
            auth_headers: dict[str, str],
            db_session: AsyncSession,
    ):
        # ----------------------------------------------------------------------
        # HTTP POST - Create a new payment
        # ----------------------------------------------------------------------
        idempotency_key = "e2e-idempotency-key-001"
        payload = {
            "amount": "250.50",
            "currency": "USD",
            "description": "E2E Test Subscription",
            "webhook_url": "https://example.com/webhooks/payment",
            "metadata": {"user_id": "usr_999", "tier": "premium"},
        }
        headers = {**auth_headers, "Idempotency-Key": idempotency_key}

        response = await client.post("/api/v1/payments/", json=payload, headers=headers)

        # Verify HTTP response schema & status code (202 Accepted)
        assert response.status_code == 202
        response_data = response.json()
        assert "payment_id" in response_data
        assert response_data["status"] == "PENDING"
        assert "created_at" in response_data

        payment_id = UUID(response_data["payment_id"])

        # ----------------------------------------------------------------------
        # DB Persistence Verification - Verify record in PostgresQL
        # ----------------------------------------------------------------------
        db_payment = await db_session.get(PaymentModel, payment_id)
        assert db_payment is not None
        assert db_payment.amount == Decimal("250.50")
        assert db_payment.currency == CurrencyEnum.USD
        assert db_payment.description == "E2E Test Subscription"
        assert db_payment.status == PaymentStatusEnum.PENDING
        assert db_payment.idempotency_key == idempotency_key
        assert db_payment.payment_metadata == {"user_id": "usr_999", "tier": "premium"}

        # ----------------------------------------------------------------------
        # Transactional Outbox Verification - Event recorded in DB
        # ----------------------------------------------------------------------
        outbox_stmt = select(OutboxModel).where(OutboxModel.event_type == "PaymentCreatedEvent")
        outbox_result = await db_session.execute(outbox_stmt)
        outbox_event = outbox_result.scalar_one_or_none()

        assert outbox_event is not None
        assert outbox_event.payload["payment_id"] == str(payment_id)
        assert outbox_event.payload["amount"] == 250.50

        # ----------------------------------------------------------------------
        # HTTP GET - Retrieve payment by ID and verify details
        # ----------------------------------------------------------------------
        get_response = await client.get(f"/api/v1/payments/{payment_id}", headers=auth_headers)
        assert get_response.status_code == 200
        get_data = get_response.json()

        assert get_data["id"] == str(payment_id)
        assert get_data["amount"] == 250.50
        assert get_data["currency"] == "USD"
        assert get_data["status"] == "PENDING"
        assert get_data["idempotency_key"] == idempotency_key

    @pytest.mark.asyncio
    async def test_idempotency_key_replay_returns_existing_payment_e2e(
            self,
            client: AsyncClient,
            auth_headers: dict[str, str],
            db_session: AsyncSession,
    ):
        idempotency_key = "e2e-replay-key-777"
        headers = {**auth_headers, "Idempotency-Key": idempotency_key}
        payload = {
            "amount": "100.00",
            "currency": "EUR",
            "description": "Idempotent Payment",
            "webhook_url": "https://example.com/callback",
            "metadata": {},
        }

        # First Request -> Creates new payment
        first_resp = await client.post("/api/v1/payments/", json=payload, headers=headers)
        assert first_resp.status_code == 202
        first_id = first_resp.json()["payment_id"]

        # Duplicate Request (Replay) -> Must return exact same payment ID
        second_resp = await client.post("/api/v1/payments/", json=payload, headers=headers)
        assert second_resp.status_code == 202
        second_id = second_resp.json()["payment_id"]

        assert first_id == second_id

        # Verify only 1 record exists in PostgreSQL for this idempotency key
        count_stmt = select(PaymentModel).where(PaymentModel.idempotency_key == idempotency_key)
        records = (await db_session.execute(count_stmt)).scalars().all()
        assert len(records) == 1

    @pytest.mark.asyncio
    async def test_unauthorized_request_without_api_key_returns_401_e2e(
            self,
            client: AsyncClient,
    ):
        payload = {
            "amount": "100.00",
            "currency": "USD",
            "description": "Unauthorized request",
            "webhook_url": "https://example.com/callback",
        }
        # No X-API-Key header provided
        response = await client.post(
            "/api/v1/payments/",
            json=payload,
            headers={"Idempotency-Key": "some-key"},
        )
        assert response.status_code == 401
