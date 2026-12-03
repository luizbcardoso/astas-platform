"""paper degree may be empty: one TEDE record (item 850) has no document type, and nothing is imputed

Revision ID: 1a0519b2f2eb
Revises: a8586be5dad0
Create Date: 2026-12-03 14:40:03.705125
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '1a0519b2f2eb'
down_revision: str | None = 'a8586be5dad0'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column('paper', 'degree',
               existing_type=sa.TEXT(),
               nullable=True,
               schema='pub')
    op.alter_column('paper', 'degree',
               existing_type=sa.TEXT(),
               nullable=True,
               schema='work')


def downgrade() -> None:
    op.alter_column('paper', 'degree',
               existing_type=sa.TEXT(),
               nullable=False,
               schema='work')
    op.alter_column('paper', 'degree',
               existing_type=sa.TEXT(),
               nullable=False,
               schema='pub')
