"""Add donation tables

Revision ID: 007
Revises: 006
Create Date: 2024-01-01 00:06:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '007'
down_revision = '006'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create donations table
    op.create_table(
        'donations',
        sa.Column('donation_id', sa.Integer(), nullable=False),
        sa.Column('donation_reference', sa.String(length=50), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('currency', sa.String(length=3), nullable=True),
        sa.Column('donation_type', sa.String(length=50), nullable=True),
        sa.Column('purpose', sa.String(length=100), nullable=True),
        sa.Column('payment_method', sa.String(length=50), nullable=True),
        sa.Column('payment_status', sa.String(length=20), nullable=True),
        sa.Column('payment_reference', sa.String(length=100), nullable=True),
        sa.Column('mpesa_receipt', sa.String(length=100), nullable=True),
        sa.Column('transaction_id', sa.String(length=100), nullable=True),
        sa.Column('receipt_number', sa.String(length=50), nullable=True),
        sa.Column('receipt_sent', sa.Boolean(), nullable=True),
        sa.Column('receipt_sent_at', sa.DateTime(), nullable=True),
        sa.Column('is_anonymous', sa.Boolean(), nullable=True),
        sa.Column('display_name', sa.String(length=100), nullable=True),
        sa.Column('tax_receipt_required', sa.Boolean(), nullable=True),
        sa.Column('tax_id', sa.String(length=50), nullable=True),
        sa.Column('organization_name', sa.String(length=200), nullable=True),
        sa.Column('thank_you_sent', sa.Boolean(), nullable=True),
        sa.Column('thank_you_sent_at', sa.DateTime(), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('donation_id'),
        sa.UniqueConstraint('donation_reference'),
        sa.UniqueConstraint('payment_reference'),
        sa.UniqueConstraint('receipt_number'),
        sa.UniqueConstraint('transaction_id')
    )
    
    op.create_index(op.f('ix_donations_user_id'), 'donations', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_donations_user_id'), table_name='donations')
    op.drop_table('donations')