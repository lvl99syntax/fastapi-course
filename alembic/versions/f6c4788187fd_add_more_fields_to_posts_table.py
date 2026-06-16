"""add more fields to posts table

Revision ID: f6c4788187fd
Revises: c159e1e9b13a
Create Date: 2026-06-16 11:59:26.156504

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f6c4788187fd'
down_revision: Union[str, Sequence[str], None] = 'c159e1e9b13a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts',
                  sa.Column('content', sa.String(), nullable = False)
                  )


def downgrade() -> None:
    op.drop_column('content')
