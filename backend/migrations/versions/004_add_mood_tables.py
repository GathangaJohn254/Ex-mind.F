"""Add mood tables

Revision ID: 004
Revises: 003
Create Date: 2024-01-01 00:03:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create moods table
    op.create_table(
        'moods',
        sa.Column('mood_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('mood_date', sa.Date(), nullable=False),
        sa.Column('overall_mood', sa.Integer(), nullable=True),
        sa.Column('anxiety_level', sa.Integer(), nullable=True),
        sa.Column('stress_level', sa.Integer(), nullable=True),
        sa.Column('energy_level', sa.Integer(), nullable=True),
        sa.Column('calmness_level', sa.Integer(), nullable=True),
        sa.Column('happiness_level', sa.Integer(), nullable=True),
        sa.Column('emotions', postgresql.JSONB(), nullable=True),
        sa.Column('factors', postgresql.JSONB(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('triggers', postgresql.JSONB(), nullable=True),
        sa.Column('location', sa.String(length=200), nullable=True),
        sa.Column('weather', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('mood_id'),
        sa.UniqueConstraint('user_id', 'mood_date', name='unique_user_mood_date')
    )
    
    op.create_index(op.f('ix_moods_user_id'), 'moods', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_moods_user_id'), table_name='moods')
    op.drop_table('moods')