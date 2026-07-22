from decimal import Decimal
import pytest

from src.application.use_cases.payment_use_cases import CreatePaymentUseCase
from src.domain.enum.payment_enums import PaymentStatusEnum
from src.domain.exceptions.payment_exceptions import InvalidAmountError
from tests.unit.factories.payment_dto_factory import CreatePaymentDTOFactory
from tests.unit.factories.payment_factory import PaymentFactory


class TestCreatePaymentUseCase:
    @staticmethod
    @pytest.mark.asyncio
    async def test_create_payment_success(fake_clock, mock_payment_repository, mock_outbox_repository, mock_uow):
        dto = CreatePaymentDTOFactory()
        mock_payment_repository.get_by_idempotency_key.return_value = None

        use_case = CreatePaymentUseCase(
            repo=mock_payment_repository,
            outbox_repo=mock_outbox_repository,
            uow=mock_uow,
            clock=fake_clock,
        )

        result = await use_case.execute(dto)

        assert result.amount == dto.amount
        assert result.status == PaymentStatusEnum.PENDING
        assert result.idempotency_key == dto.idempotency_key

        mock_payment_repository.get_by_idempotency_key.assert_awaited_once_with(idempotency_key=dto.idempotency_key)
        mock_payment_repository.save.assert_awaited_once_with(payment=result)
        mock_outbox_repository.save.assert_awaited_once()
        mock_uow.commit.assert_awaited_once()

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "is_existing_payment, dto_kwargs, repo_save_exception, expected_exception",
        [
            # Idempotency key hit (returns existing payment without re-saving)
            (True, {}, None, None),
            # Invalid DTO amount (raises InvalidAmountError)
            (False, {"amount": Decimal("-50.00")}, None, InvalidAmountError),
            # DB Save exception (raises RuntimeError)
            (False, {}, RuntimeError("DB Connection Error"), RuntimeError)

        ]
    )
    async def test_create_payment_failures_and_edge_cases(
            fake_clock,
            mock_payment_repository,
            mock_outbox_repository,
            mock_uow,
            is_existing_payment,
            dto_kwargs,
            repo_save_exception,
            expected_exception,
    ):
        dto = CreatePaymentDTOFactory(**dto_kwargs)

        if is_existing_payment:
            saved_payment = PaymentFactory(clock=fake_clock, idempotency_key=dto.idempotency_key)
            mock_payment_repository.get_by_idempotency_key.return_value = saved_payment
        else:
            saved_payment = None
            mock_payment_repository.get_by_idempotency_key.return_value = None

        if repo_save_exception:
            mock_payment_repository.save.side_effect = repo_save_exception

        use_case = CreatePaymentUseCase(
            repo=mock_payment_repository,
            outbox_repo=mock_outbox_repository,
            uow=mock_uow,
            clock=fake_clock,
        )

        if expected_exception:
            with pytest.raises(expected_exception):
                await use_case.execute(dto)

            mock_uow.commit.assert_not_called()
        else:
            result = await use_case.execute(dto)
            assert result == saved_payment
            mock_payment_repository.save.assert_not_called()
            mock_uow.commit.assert_not_called()
