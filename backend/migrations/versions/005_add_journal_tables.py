"""Add journal tables

Revision ID: 005
Revises: 004
Create Date: 2024-01-01 00:04:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create journals table
    op.create_table(
        'journals',
        sa.Column('journal_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('entry_type', sa.String(length=50), nullable=True),
        sa.Column('mood_id', sa.Integer(), nullable=True),
        sa.Column('tags', postgresql.JSONB(), nullable=True),
        sa.Column('sentiment_score', sa.Float(), nullable=True),
        sa.Column('sentiment_label', sa.String(length=20), nullable=True),
        sa.Column('keywords', postgresql.JSONB(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('is_private', sa.Boolean(), nullable=True),
        sa.Column('shared_with', postgresql.JSONB(), nullable=True),
        sa.Column('attachments', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['mood_id'], ['moods.mood_id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('journal_id')
    )
    
    op.create_index(op.f('ix_journals_user_id'), 'journals', ['user_id'])


def downgrade() -> None:
    op.drop_index(op.f('ix_journals_user_id'), table_name='journals')
    op.drop_table('journals')