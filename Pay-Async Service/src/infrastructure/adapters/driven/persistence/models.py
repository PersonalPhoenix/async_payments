from datetime import datetime
from decimal import Decimal
from typing import Any
import uuid

from sqlalchemy import DateTime, Enum, JSON, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from src.domain.enum.outbox_enums import OutboxStatusEnum
from src.domain.enum.payment_enums import CurrencyEnum, PaymentStatusEnum


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


class PaymentModel(Base):
    """SQLAlchemy model for the payments table."""

    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(precision=15, scale=2), nullable=False)
    currency: Mapped[CurrencyEnum] = mapped_column(Enum(CurrencyEnum, values_callable=lambda x: [item.value for item in x]), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[PaymentStatusEnum] = mapped_column(Enum(PaymentStatusEnum, values_callable=lambda x: [item.value for item in x]), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    webhook_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    # Map Python attribute `payment_metadata` to the database column `metadata`
    # to avoid conflict with SQLAlchemy's reserved `metadata` attribute.
    payment_metadata: Mapped[dict[str, Any]] = mapped_column("metadata", JSON, nullable=False, default=dict)


class OutboxModel(Base):
    """SQLAlchemy model for the outbox events table."""

    __tablename__ = "outbox"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    event_type: Mapped[str] = mapped_column(String(255), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[OutboxStatusEnum] = mapped_column(Enum(OutboxStatusEnum, values_callable=lambda x: [item.value for item in x]), nullable=False, default=OutboxStatusEnum.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
