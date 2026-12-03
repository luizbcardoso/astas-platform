"""section tokens: Qwen3 tokens of each section's text (E4-04)

Revision ID: 5c3e1d7a9b42
Revises: 1a0519b2f2eb
Create Date: 2026-12-03 20:40:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '5c3e1d7a9b42'
down_revision: str | None = '1a0519b2f2eb'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column('paper_section', sa.Column('tokens', sa.Integer(), nullable=True), schema='work')


def downgrade() -> None:
    op.drop_column('paper_section', 'tokens', schema='work')
