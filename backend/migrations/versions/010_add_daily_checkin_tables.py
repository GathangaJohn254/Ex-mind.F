"""Add daily check-in tables

Revision ID: 010
Revises: 009
Create Date: 2024-01-01 00:09:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '010'
down_revision = '009'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create daily_checkins table
    op.create_table(
        'daily_checkins',
        sa.Column('checkin_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('checkin_date', sa.Date(), nullable=False),
        sa.Column('mood_rating', sa.Integer(), nullable=True),
        sa.Column('energy_level', sa.Integer(), nullable=True),
        sa.Column('anxiety_level', sa.Integer(), nullable=True),
        sa.Column('stress_level', sa.Integer(), nullable=True),
        sa.Column('sleep_quality', sa.Integer(), nullable=True),
        sa.Column('sleep_hours', sa.Float(), nullable=True),
        sa.Column('physical_feeling', sa.Integer(), nullable=True),
        sa.Column('exercise_minutes', sa.Integer(), nullable=True),
        sa.Column('water_intake', sa.Integer(), nullable=True),
        sa.Column('activities', postgresql.JSONB(), nullable=True),
        sa.Column('symptoms', postgresql.JSONB(), nullable=True),
        sa.Column('gratitude_entries', postgresql.JSONB(), nullable=True),
        sa.Column('wins', sa.Text(), nullable=True),
        sa.Column('challenges', sa.Text(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('tomorrow_goals', postgresql.JSONB(), nullable=True),
        sa.Column('self_care', postgresql.JSONB(), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('risk_factors', postgresql.JSONB(), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('streak_day', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('checkin_id'),
        sa.UniqueConstraint('user_id', 'checkin_date', name='unique_user_checkin')
    )
    
    op.create_index(op.f('ix_daily_checkins_user_id'), 'daily_checkins', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_daily_checkins_user_id'), table_name='daily_checkins')
    op.drop_table('daily_checkins')