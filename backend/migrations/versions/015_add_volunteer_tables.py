"""Add volunteer management tables

Revision ID: 015
Revises: 014
Create Date: 2024-01-01 00:14:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '015'
down_revision = '014'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Already created volunteers table in migration 006
    # Add any additional volunteer-related tables if needed
    pass


def downgrade() -> None:
    pass