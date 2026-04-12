"""Add user preferences tables

Revision ID: 012
Revises: 011
Create Date: 2024-01-01 00:11:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '012'
down_revision = '011'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create user_preferences table
    op.create_table(
        'user_preferences',
        sa.Column('pref_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('theme', sa.String(length=20), nullable=True),
        sa.Column('language', sa.String(length=10), nullable=True),
        sa.Column('font_size', sa.String(length=10), nullable=True),
        sa.Column('reduced_motion', sa.Boolean(), nullable=True),
        sa.Column('high_contrast', sa.Boolean(), nullable=True),
        sa.Column('color_scheme', sa.String(length=20), nullable=True),
        sa.Column('notifications', postgresql.JSONB(), nullable=True),
        sa.Column('privacy', postgresql.JSONB(), nullable=True),
        sa.Column('ai_voice', postgresql.JSONB(), nullable=True),
        sa.Column('accessibility', postgresql.JSONB(), nullable=True),
        sa.Column('dashboard', postgresql.JSONB(), nullable=True),
        sa.Column('content', postgresql.JSONB(), nullable=True),
        sa.Column('communication', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('pref_id'),
        sa.UniqueConstraint('user_id')
    )


def downgrade() -> None:
    op.drop_table('user_preferences')