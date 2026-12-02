"""job queue indexes: at most one running job (FR-A13) and a fast lookup of queued jobs

Revision ID: 4a2f141c9b5b
Revises: 79b32042084d
Create Date: 2026-12-02 04:24:11.121888
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '4a2f141c9b5b'
down_revision: str | None = '79b32042084d'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index('ix_job_queued', 'job', ['id'], unique=False, schema='work', postgresql_where=sa.text("status = 'queued'"))
    op.create_index('uq_job_one_running', 'job', ['status'], unique=True, schema='work', postgresql_where=sa.text("status = 'running'"))


def downgrade() -> None:
    op.drop_index('uq_job_one_running', table_name='job', schema='work', postgresql_where=sa.text("status = 'running'"))
    op.drop_index('ix_job_queued', table_name='job', schema='work', postgresql_where=sa.text("status = 'queued'"))
