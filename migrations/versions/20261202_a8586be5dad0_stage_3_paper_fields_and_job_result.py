"""stage 3: paper fields from Paper 1 (embargo, funding, research line, program name, merged handles),
year taken from a duplicate twin, and the result of each job

Revision ID: a8586be5dad0
Revises: 4a2f141c9b5b
Create Date: 2026-12-02 21:29:22.859455
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = 'a8586be5dad0'
down_revision: str | None = '4a2f141c9b5b'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


YEAR_SOURCE = {"old": "year_source IN ('metadata', 'cover')", "new": "year_source IN ('metadata', 'duplicate', 'cover')"}


def year_source_check(rule: str) -> None:
    for schema in ("work", "pub"):
        op.drop_constraint("ck_paper_year_source", "paper", schema=schema, type_="check")
        op.create_check_constraint("ck_paper_year_source", "paper", YEAR_SOURCE[rule], schema=schema)


def upgrade() -> None:
    year_source_check("new")
    op.add_column('paper', sa.Column('embargo_until', sa.Date(), nullable=True), schema='pub')
    op.add_column('paper', sa.Column('funding', sa.ARRAY(sa.Text()), server_default=sa.text("'{}'::text[]"), nullable=False), schema='pub')
    op.add_column('paper', sa.Column('research_line', sa.Text(), nullable=True), schema='pub')
    op.add_column('paper', sa.Column('program_name', sa.Text(), nullable=True), schema='pub')
    op.add_column('paper', sa.Column('merged_handles', sa.ARRAY(sa.Text()), server_default=sa.text("'{}'::text[]"), nullable=False), schema='pub')
    op.add_column('job', sa.Column('result', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False), schema='work')
    op.add_column('paper', sa.Column('embargo_until', sa.Date(), nullable=True), schema='work')
    op.add_column('paper', sa.Column('funding', sa.ARRAY(sa.Text()), server_default=sa.text("'{}'::text[]"), nullable=False), schema='work')
    op.add_column('paper', sa.Column('research_line', sa.Text(), nullable=True), schema='work')
    op.add_column('paper', sa.Column('program_name', sa.Text(), nullable=True), schema='work')
    op.add_column('paper', sa.Column('merged_handles', sa.ARRAY(sa.Text()), server_default=sa.text("'{}'::text[]"), nullable=False), schema='work')


def downgrade() -> None:
    year_source_check("old")
    op.drop_column('paper', 'merged_handles', schema='work')
    op.drop_column('paper', 'program_name', schema='work')
    op.drop_column('paper', 'research_line', schema='work')
    op.drop_column('paper', 'funding', schema='work')
    op.drop_column('paper', 'embargo_until', schema='work')
    op.drop_column('job', 'result', schema='work')
    op.drop_column('paper', 'merged_handles', schema='pub')
    op.drop_column('paper', 'program_name', schema='pub')
    op.drop_column('paper', 'research_line', schema='pub')
    op.drop_column('paper', 'funding', schema='pub')
    op.drop_column('paper', 'embargo_until', schema='pub')
