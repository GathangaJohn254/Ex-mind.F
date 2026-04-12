"""Add crisis tables

Revision ID: 014
Revises: 013
Create Date: 2024-01-01 00:13:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '014'
down_revision = '013'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create crisis_alerts table
    op.create_table(
        'crisis_alerts',
        sa.Column('alert_id', sa.Integer(), nullable=False),
        sa.Column('alert_reference', sa.String(length=50), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=True),
        sa.Column('volunteer_id', sa.Integer(), nullable=True),
        sa.Column('detection_method', sa.String(length=50), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=False),
        sa.Column('risk_level', sa.String(length=20), nullable=True),
        sa.Column('trigger_keywords', postgresql.JSONB(), nullable=True),
        sa.Column('trigger_messages', postgresql.JSONB(), nullable=True),
        sa.Column('sentiment_scores', postgresql.JSONB(), nullable=True),
        sa.Column('context', postgresql.JSONB(), nullable=True),
        sa.Column('escalated', sa.Boolean(), nullable=True),
        sa.Column('escalated_at', sa.DateTime(), nullable=True),
        sa.Column('escalation_method', sa.String(length=50), nullable=True),
        sa.Column('escalation_details', postgresql.JSONB(), nullable=True),
        sa.Column('volunteer_assigned_at', sa.DateTime(), nullable=True),
        sa.Column('volunteer_response_time', sa.Integer(), nullable=True),
        sa.Column('volunteer_notes', sa.Text(), nullable=True),
        sa.Column('resolved', sa.Boolean(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('resolution_method', sa.String(length=50), nullable=True),
        sa.Column('resolution_notes', sa.Text(), nullable=True),
        sa.Column('outcome', sa.String(length=50), nullable=True),
        sa.Column('followup_required', sa.Boolean(), nullable=True),
        sa.Column('followup_completed', sa.Boolean(), nullable=True),
        sa.Column('followup_completed_at', sa.DateTime(), nullable=True),
        sa.Column('followup_notes', sa.Text(), nullable=True),
        sa.Column('detected_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.conv_id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['volunteer_id'], ['volunteers.volunteer_id'], ),
        sa.PrimaryKeyConstraint('alert_id'),
        sa.UniqueConstraint('alert_reference')
    )
    
    op.create_index(op.f('ix_crisis_alerts_user_id'), 'crisis_alerts', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_crisis_alerts_user_id'), table_name='crisis_alerts')
    op.drop_table('crisis_alerts')