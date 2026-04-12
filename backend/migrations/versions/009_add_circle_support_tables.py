"""Add circle support tables

Revision ID: 009
Revises: 008
Create Date: 2024-01-01 00:08:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '009'
down_revision = '008'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create circle_support table
    op.create_table(
        'circle_support',
        sa.Column('circle_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('member_id', sa.Integer(), nullable=False),
        sa.Column('relationship', sa.String(length=50), nullable=True),
        sa.Column('nickname', sa.String(length=100), nullable=True),
        sa.Column('permissions', postgresql.JSONB(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=True),
        sa.Column('is_emergency_contact', sa.Boolean(), nullable=True),
        sa.Column('invitation_token', sa.String(length=100), nullable=True),
        sa.Column('invitation_sent_at', sa.DateTime(), nullable=True),
        sa.Column('invitation_accepted_at', sa.DateTime(), nullable=True),
        sa.Column('invitation_expires_at', sa.DateTime(), nullable=True),
        sa.Column('notification_prefs', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['member_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('circle_id'),
        sa.UniqueConstraint('invitation_token'),
        sa.UniqueConstraint('user_id', 'member_id', name='unique_circle_member')
    )
    
    op.create_index(op.f('ix_circle_support_member_id'), 'circle_support', ['member_id'])
    op.create_index(op.f('ix_circle_support_user_id'), 'circle_support', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_circle_support_user_id'), table_name='circle_support')
    op.drop_index(op.f('ix_circle_support_member_id'), table_name='circle_support')
    op.drop_table('circle_support')