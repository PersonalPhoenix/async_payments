from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID
from pydantic import BaseModel, Field, field_validator

from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum


class CreatePaymentRequest(BaseModel):
    """Schema for validating payment creation request."""
    amount: Decimal = Field(..., gt=0, description="Amount must be greater than zero")
    currency: CurrencyEnum = Field(..., description="Payment currency (RUB, USD, EUR)")
    description: str = Field(..., min_length=1, max_length=500, description="Payment description")
    webhook_url: str = Field(..., description="Webhook URL for payment notifications")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional custom metadata")

    @field_validator("webhook_url")
    @classmethod
    def validate_webhook_url(cls, value: str) -> str:
        if not (value.startswith("http://") or value.startswith("https://")):
            raise ValueError("webhook_url must start with http:// or https://")
        return value

    model_config = {
        "json_schema_extra": {
            "example": {
                "amount": 2500.00,
                "currency": "USD",
                "description": "Покупка лицензии на ПО",
                "webhook_url": "https://httpbin.org/post",
                "metadata": {
                    "customer_email": "client@example.com",
                    "tier": "enterprise"
                }
            }
        }
    }


class PaymentResponse(BaseModel):
    """Schema for 202 Accepted payment creation response."""

    payment_id: UUID
    status: PaymentStatusEnum
    created_at: datetime


class PaymentDetailResponse(BaseModel):
    """Schema for detailed payment information (GET endpoint)."""

    id: UUID
    amount: Decimal
    currency: CurrencyEnum
    description: str
    status: PaymentStatusEnum
    idempotency_key: str
    webhook_url: str
    created_at: datetime
    updated_at: datetime
    metadata: dict[str, Any]

    model_config = {
        "from_attributes": True
    }
