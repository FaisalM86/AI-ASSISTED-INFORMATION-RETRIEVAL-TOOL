"""Create retrieval_units table

Revision ID: 000
Revises:
Create Date: 2026-01-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID


# revision identifiers, used by Alembic.
revision: str = '000'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Check if table already exists
    from sqlalchemy import inspect
    bind = op.get_bind()
    inspector = inspect(bind)

    if 'retrieval_units' not in inspector.get_table_names():
        # Create retrieval_units table
        op.create_table(
            'retrieval_units',
            sa.Column('id', UUID(as_uuid=True), primary_key=True, nullable=False),
            sa.Column('document_id', UUID(as_uuid=True), nullable=False),
            sa.Column('paragraph_id', sa.String(), nullable=False),
            sa.Column('content', sa.Text(), nullable=False),
            sa.Column('section_reference', sa.String(), nullable=False),
            sa.Column('embedding_indexed', sa.Boolean(), nullable=False, server_default='false'),
            sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['document_id'], ['documents.id'], name='fk_retrieval_units_document_id'),
            sa.PrimaryKeyConstraint('id')
        )

        # Create indexes
        op.create_index('ix_retrieval_units_document_id', 'retrieval_units', ['document_id'])
        op.create_index('ix_retrieval_units_paragraph_id', 'retrieval_units', ['paragraph_id'])


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_retrieval_units_paragraph_id', table_name='retrieval_units')
    op.drop_index('ix_retrieval_units_document_id', table_name='retrieval_units')

    # Drop table
    op.drop_table('retrieval_units')
