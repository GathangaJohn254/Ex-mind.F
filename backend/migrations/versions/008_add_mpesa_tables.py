"""Add M-Pesa transaction tables

Revision ID: 008
Revises: 007
Create Date: 2024-01-01 00:07:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '008'
down_revision = '007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create mpesa_transactions table
    op.create_table(
        'mpesa_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('transaction_id', sa.String(length=100), nullable=False),
        sa.Column('donation_id', sa.Integer(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('phone_number', sa.String(length=15), nullable=False),
        sa.Column('account_reference', sa.String(length=50), nullable=True),
        sa.Column('transaction_desc', sa.String(length=200), nullable=True),
        sa.Column('merchant_request_id', sa.String(length=100), nullable=True),
        sa.Column('checkout_request_id', sa.String(length=100), nullable=True),
        sa.Column('response_code', sa.String(length=10), nullable=True),
        sa.Column('response_description', sa.String(length=200), nullable=True),
        sa.Column('customer_message', sa.String(length=200), nullable=True),
        sa.Column('callback_data', postgresql.JSONB(), nullable=True),
        sa.Column('result_code', sa.String(length=10), nullable=True),
        sa.Column('result_desc', sa.String(length=200), nullable=True),
        sa.Column('mpesa_receipt', sa.String(length=100), nullable=True),
        sa.Column('transaction_date', sa.DateTime(), nullable=True),
        sa.Column('phone_number_paid', sa.String(length=15), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('callback_received_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['donation_id'], ['donations.donation_id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('checkout_request_id'),
        sa.UniqueConstraint('transaction_id')
    )
    
    op.create_index(op.f('ix_mpesa_transactions_checkout_request_id'), 'mpesa_transactions', ['checkout_request_id'])
    op.create_index(op.f('ix_mpesa_transactions_user_id'), 'mpesa_transactions', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_mpesa_transactions_user_id'), table_name='mpesa_transactions')
    op.drop_index(op.f('ix_mpesa_transactions_checkout_request_id'), table_name='mpesa_transactions')
    op.drop_table('mpesa_transactions')