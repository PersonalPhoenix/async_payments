from uuid import UUID

from fastapi import APIRouter, Depends

from src.application.dto.payment_dto import CreatePaymentDTO


router = APIRouter(
    prefix='payments/',
    tags=['Payments'],
)


@router.post('/')
def create_payment(body: CreatePaymentRequest, use_case = Depends(...)):
    dto = CreatePaymentDTO(amount=body.amount, currency=body.currency)
    payment = use_case.execute(dto)
    return PaymentResponse.from_domain(payment)


@router.get('/{payment_id}')
def get_payment(payment_id: UUID, use_case = Depends(...)):
    payment = use_case.execute(payment_id)
    return PaymentResponse.from_domain(payment)
