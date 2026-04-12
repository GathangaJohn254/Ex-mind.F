"""Add bookings tables

Revision ID: 006
Revises: 005
Create Date: 2024-01-01 00:05:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '006'
down_revision = '005'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create volunteers table first
    op.create_table(
        'volunteers',
        sa.Column('volunteer_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('volunteer_number', sa.String(length=50), nullable=True),
        sa.Column('join_date', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('training_completed', sa.Boolean(), nullable=True),
        sa.Column('training_level', sa.String(length=50), nullable=True),
        sa.Column('training_certified_at', sa.DateTime(), nullable=True),
        sa.Column('certifications', postgresql.JSONB(), nullable=True),
        sa.Column('availability', postgresql.JSONB(), nullable=True),
        sa.Column('timezone', sa.String(length=50), nullable=True),
        sa.Column('expertise', postgresql.JSONB(), nullable=True),
        sa.Column('languages', postgresql.JSONB(), nullable=True),
        sa.Column('total_sessions', sa.Integer(), nullable=True),
        sa.Column('total_crisis_handled', sa.Integer(), nullable=True),
        sa.Column('avg_response_time', sa.Integer(), nullable=True),
        sa.Column('avg_rating', sa.Float(), nullable=True),
        sa.Column('rating_count', sa.Integer(), nullable=True),
        sa.Column('is_online', sa.Boolean(), nullable=True),
        sa.Column('current_load', sa.Integer(), nullable=True),
        sa.Column('max_concurrent', sa.Integer(), nullable=True),
        sa.Column('last_active', sa.DateTime(), nullable=True),
        sa.Column('supervisor_id', sa.Integer(), nullable=True),
        sa.Column('supervision_notes', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ),
        sa.ForeignKeyConstraint(['supervisor_id'], ['volunteers.volunteer_id'], ),
        sa.PrimaryKeyConstraint('volunteer_id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('user_id'),
        sa.UniqueConstraint('volunteer_number')
    )
    
    # Create bookings table
    op.create_table(
        'bookings',
        sa.Column('booking_id', sa.Integer(), nullable=False),
        sa.Column('booking_reference', sa.String(length=50), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('volunteer_id', sa.Integer(), nullable=False),
        sa.Column('session_type', sa.String(length=50), nullable=True),
        sa.Column('session_mode', sa.String(length=20), nullable=True),
        sa.Column('duration_minutes', sa.Integer(), nullable=True),
        sa.Column('scheduled_start', sa.DateTime(), nullable=False),
        sa.Column('scheduled_end', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('cancellation_reason', sa.Text(), nullable=True),
        sa.Column('reschedule_count', sa.Integer(), nullable=True),
        sa.Column('topics', postgresql.JSONB(), nullable=True),
        sa.Column('user_notes', sa.Text(), nullable=True),
        sa.Column('volunteer_notes', sa.Text(), nullable=True),
        sa.Column('private_notes', sa.Text(), nullable=True),
        sa.Column('meeting_link', sa.String(length=500), nullable=True),
        sa.Column('meeting_password', sa.String(length=100), nullable=True),
        sa.Column('meeting_id', sa.String(length=100), nullable=True),
        sa.Column('reminder_sent', sa.Boolean(), nullable=True),
        sa.Column('reminder_sent_at', sa.DateTime(), nullable=True),
        sa.Column('reminder_count', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('cancelled_at', sa.DateTime(), nullable=True),
        sa.Column('confirmed_at', sa.DateTime(), nullable=True),
        sa.Column('user_rating', sa.Integer(), nullable=True),
        sa.Column('user_feedback', sa.Text(), nullable=True),
        sa.Column('volunteer_rating', sa.Integer(), nullable=True),
        sa.Column('volunteer_feedback', sa.Text(), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['volunteer_id'], ['volunteers.volunteer_id'], ),
        sa.PrimaryKeyConstraint('booking_id'),
        sa.UniqueConstraint('booking_reference')
    )
    
    op.create_index(op.f('ix_bookings_user_id'), 'bookings', ['user_id'])
    op.create_index(op.f('ix_bookings_volunteer_id'), 'bookings', ['volunteer_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_bookings_volunteer_id'), table_name='bookings')
    op.drop_index(op.f('ix_bookings_user_id'), table_name='bookings')
    op.drop_table('bookings')
    op.drop_table('volunteers')