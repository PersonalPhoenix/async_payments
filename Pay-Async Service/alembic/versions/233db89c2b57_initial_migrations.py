"""Initial migrations

Revision ID: 233db89c2b57
Revises: 
Create Date: 2026-07-14 02:31:44.586264

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '233db89c2b57'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('outbox',
                    sa.Column('id', sa.Uuid(), nullable=False),
                    sa.Column('event_type', sa.String(length=255), nullable=False),
                    sa.Column('payload', sa.JSON(), nullable=False),
                    sa.Column('status', sa.String(length=50), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_table('payments',
                    sa.Column('id', sa.Uuid(), nullable=False),
                    sa.Column('amount', sa.Numeric(precision=15, scale=2), nullable=False),
                    sa.Column('currency', sa.Enum('RUB', 'USD', 'EUR', name='currencyenum'), nullable=False),
                    sa.Column('description', sa.String(length=500), nullable=False),
                    sa.Column('status', sa.Enum('PENDING', 'SUCCEEDED', 'FAILED', name='paymentstatusenum'),
                              nullable=False),
                    sa.Column('idempotency_key', sa.String(length=255), nullable=False),
                    sa.Column('webhook_url', sa.String(length=2048), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
                    sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
                    sa.Column('metadata', sa.JSON(), nullable=False),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_index(op.f('ix_payments_idempotency_key'), 'payments', ['idempotency_key'], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_payments_idempotency_key'), table_name='payments')
    op.drop_table('payments')
    op.drop_table('outbox')
