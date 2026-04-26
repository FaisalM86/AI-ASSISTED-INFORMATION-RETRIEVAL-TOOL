"""Add indexing metadata to retrieval_units

Revision ID: 002_add_indexing_metadata
Revises: 001_add_unique_constraint_paragraph_id
Create Date: 2026-01-21

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Check if column already exists
    from sqlalchemy import inspect
    bind = op.get_bind()
    inspector = inspect(bind)

    columns = [col['name'] for col in inspector.get_columns('retrieval_units')]

    if 'last_indexed_at' not in columns:
        # Add last_indexed_at column
        op.add_column('retrieval_units', sa.Column('last_indexed_at', sa.DateTime(), nullable=True))

    # Check if index already exists
    indexes = [idx['name'] for idx in inspector.get_indexes('retrieval_units')]

    if 'ix_retrieval_units_embedding_indexed' not in indexes:
        # Add index on embedding_indexed for efficient queries
        op.create_index(op.f('ix_retrieval_units_embedding_indexed'), 'retrieval_units', ['embedding_indexed'], unique=False)


def downgrade() -> None:
    # Drop index
    op.drop_index(op.f('ix_retrieval_units_embedding_indexed'), table_name='retrieval_units')
    
    # Drop column
    op.drop_column('retrieval_units', 'last_indexed_at')
