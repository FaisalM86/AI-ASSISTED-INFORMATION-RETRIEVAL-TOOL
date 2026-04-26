"""Add unique constraint to RetrievalUnit.paragraph_id

Revision ID: 001
Revises:
Create Date: 2026-01-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = '000'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Check if constraint already exists
    from sqlalchemy import inspect
    bind = op.get_bind()
    inspector = inspect(bind)

    # Get existing constraints
    constraints = inspector.get_unique_constraints('retrieval_units')
    constraint_names = [c['name'] for c in constraints]

    if 'uq_retrieval_units_paragraph_id' not in constraint_names:
        # Add unique constraint to paragraph_id
        op.create_unique_constraint(
            'uq_retrieval_units_paragraph_id',
            'retrieval_units',
            ['paragraph_id']
        )


def downgrade() -> None:
    # Remove unique constraint from paragraph_id
    op.drop_constraint(
        'uq_retrieval_units_paragraph_id',
        'retrieval_units',
        type_='unique'
    )
