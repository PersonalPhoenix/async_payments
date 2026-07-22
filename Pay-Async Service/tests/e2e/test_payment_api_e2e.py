from uuid import UUID
from decimal import Decimal
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum
from src.infrastructure.adapters.driven.persistence.models import PaymentModel, OutboxModel
from tests.factories.payment_dto_factory import CreatePaymentDTOFactory


class TestPaymentApiE2E:
    """End-to-End integration test suite for Payment REST API.

    Verifies full HTTP lifecycle, authentication, database persistence, 
    transactional outbox pattern, and idempotency guarantees using factories.
    """

    @pytest.mark.asyncio
    async def test_full_payment_lifecycle_e2e(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        db_session: AsyncSession,
    ):
        # ----------------------------------------------------------------------
        # Generate payload dynamically via CreatePaymentDTOFactory
        # ----------------------------------------------------------------------
        dto = CreatePaymentDTOFactory()
        payload = {
            "amount": str(dto.amount),
            "currency": dto.currency.value,
            "description": dto.description,
            "webhook_url": dto.webhook_url,
            "metadata": dto.metadata,
        }
        headers = {**auth_headers, "Idempotency-Key": dto.idempotency_key}

        response = await client.post("/api/v1/payments/", json=payload, headers=headers)

        # Verify HTTP response schema & status code (202 Accepted)
        assert response.status_code == 202
        response_data = response.json()
        assert "payment_id" in response_data
        assert response_data["status"] == PaymentStatusEnum.PENDING.value
        assert "created_at" in response_data

        payment_id = UUID(response_data["payment_id"])

        # ----------------------------------------------------------------------
        # DB Persistence Verification - Compare directly with DTO
        # ----------------------------------------------------------------------
        db_payment = await db_session.get(PaymentModel, payment_id)
        assert db_payment is not None
        assert db_payment.amount == dto.amount
        assert db_payment.currency == dto.currency
        assert db_payment.description == dto.description
        assert db_payment.status == PaymentStatusEnum.PENDING
        assert db_payment.idempotency_key == dto.idempotency_key
        assert db_payment.payment_metadata == dto.metadata

        # ----------------------------------------------------------------------
        # Transactional Outbox Verification - Compare with DTO
        # ----------------------------------------------------------------------
        outbox_stmt = select(OutboxModel).where(OutboxModel.event_type == "payments.new")
        outbox_result = await db_session.execute(outbox_stmt)
        outbox_event = outbox_result.scalar_one_or_none()

        assert outbox_event is not None
        assert outbox_event.payload["payment_id"] == str(payment_id)
        assert Decimal(str(outbox_event.payload["amount"])) == dto.amount

        # ----------------------------------------------------------------------
        # HTTP GET - Retrieve payment by ID and compare with DTO
        # ----------------------------------------------------------------------
        get_response = await client.get(f"/api/v1/payments/{payment_id}", headers=auth_headers)
        assert get_response.status_code == 200
        get_data = get_response.json()

        assert get_data["id"] == str(payment_id)
        assert Decimal(get_data["amount"]) == dto.amount
        assert get_data["currency"] == dto.currency.value
        assert get_data["status"] == PaymentStatusEnum.PENDING.value
        assert get_data["idempotency_key"] == dto.idempotency_key

    @pytest.mark.asyncio
    async def test_idempotency_key_replay_returns_existing_payment_e2e(
        self,
        client: AsyncClient,
        auth_headers: dict[str, str],
        db_session: AsyncSession,
    ):
        dto = CreatePaymentDTOFactory()
        headers = {**auth_headers, "Idempotency-Key": dto.idempotency_key}
        payload = {
            "amount": str(dto.amount),
            "currency": dto.currency.value,
            "description": dto.description,
            "webhook_url": dto.webhook_url,
            "metadata": dto.metadata,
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
        count_stmt = select(PaymentModel).where(PaymentModel.idempotency_key == dto.idempotency_key)
        records = (await db_session.execute(count_stmt)).scalars().all()
        assert len(records) == 1

    @pytest.mark.asyncio
    async def test_unauthorized_request_without_api_key_returns_401_e2e(
        self,
        client: AsyncClient,
    ):
        dto = CreatePaymentDTOFactory()
        payload = {
            "amount": str(dto.amount),
            "currency": dto.currency.value,
            "description": dto.description,
            "webhook_url": dto.webhook_url,
        }
        # No X-API-Key header provided
        response = await client.post(
            "/api/v1/payments/",
            json=payload,
            headers={"Idempotency-Key": dto.idempotency_key},
        )
        assert response.status_code == 401
