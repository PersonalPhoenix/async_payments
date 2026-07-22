import pytest
from sqlalchemy.exc import IntegrityError

from tests.factories.payment_factory import PaymentFactory


class TestSqlAlchemyPaymentRepository:

    @pytest.mark.asyncio
    async def test_save_and_get_payment(self, payment_repository, fake_clock, db_session):
        payment = PaymentFactory(clock=fake_clock)

        await payment_repository.save(payment)
        await db_session.flush()

        retrieved_payment = await payment_repository.get(payment.id)

        assert retrieved_payment is not None
        assert retrieved_payment.id == payment.id
        assert retrieved_payment.amount == payment.amount
        assert retrieved_payment.currency == payment.currency
        assert retrieved_payment.description == payment.description
        assert retrieved_payment.status == payment.status
        assert retrieved_payment.idempotency_key == payment.idempotency_key
        assert retrieved_payment.webhook_url == payment.webhook_url
        assert retrieved_payment.metadata == payment.metadata

    @pytest.mark.asyncio
    async def test_get_by_idempotency_key(self, payment_repository, fake_clock, db_session):
        payment = PaymentFactory(clock=fake_clock, idempotency_key="unique-test-key-999")
        await payment_repository.save(payment)
        await db_session.flush()

        found_payment = await payment_repository.get_by_idempotency_key("unique-test-key-999")

        assert found_payment is not None
        assert found_payment.id == payment.id

    @pytest.mark.asyncio
    async def test_idempotency_key_unique_constraint(self, payment_repository, fake_clock, db_session):
        same_key = "duplicate-key-123"
        payment1 = PaymentFactory(clock=fake_clock, idempotency_key=same_key)
        payment2 = PaymentFactory(clock=fake_clock, idempotency_key=same_key)
        await payment_repository.save(payment1)
        await db_session.flush()

        await payment_repository.save(payment2)

        with pytest.raises(IntegrityError):
            await db_session.flush()
