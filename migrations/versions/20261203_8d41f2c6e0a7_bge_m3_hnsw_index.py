"""bge-m3 HNSW index: one partial index per embedding model (D42), cosine distance on 1024 dimensions (E4-07)

Revision ID: 8d41f2c6e0a7
Revises: 5c3e1d7a9b42
Create Date: 2026-12-03 20:50:00.000000
"""
from collections.abc import Sequence

from alembic import op

revision: str = '8d41f2c6e0a7'
down_revision: str | None = '5c3e1d7a9b42'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE INDEX embedding_bge_m3_hnsw ON work.embedding "
               "USING hnsw ((vector::vector(1024)) vector_cosine_ops) WHERE model = 'bge-m3'")


def downgrade() -> None:
    op.execute("DROP INDEX work.embedding_bge_m3_hnsw")
