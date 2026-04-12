"""Add report tables

Revision ID: 013
Revises: 012
Create Date: 2024-01-01 00:12:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '013'
down_revision = '012'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create reports table
    op.create_table(
        'reports',
        sa.Column('report_id', sa.Integer(), nullable=False),
        sa.Column('report_reference', sa.String(length=50), nullable=False),
        sa.Column('generated_by', sa.Integer(), nullable=False),
        sa.Column('report_type', sa.String(length=50), nullable=True),
        sa.Column('report_format', sa.String(length=10), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('start_date', sa.DateTime(), nullable=True),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('date_range_type', sa.String(length=20), nullable=True),
        sa.Column('filters', postgresql.JSONB(), nullable=True),
        sa.Column('summary', postgresql.JSONB(), nullable=True),
        sa.Column('metrics', postgresql.JSONB(), nullable=True),
        sa.Column('charts', postgresql.JSONB(), nullable=True),
        sa.Column('file_url', sa.String(length=500), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('file_name', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('progress', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('is_scheduled', sa.Boolean(), nullable=True),
        sa.Column('schedule_cron', sa.String(length=100), nullable=True),
        sa.Column('last_generated', sa.DateTime(), nullable=True),
        sa.Column('next_generation', sa.DateTime(), nullable=True),
        sa.Column('recipients', postgresql.JSONB(), nullable=True),
        sa.Column('download_count', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['generated_by'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('report_id'),
        sa.UniqueConstraint('report_reference')
    )


def downgrade() -> None:
    op.drop_table('reports')