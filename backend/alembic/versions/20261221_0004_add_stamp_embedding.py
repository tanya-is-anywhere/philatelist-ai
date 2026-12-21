"""Add optional DINOv2-small embeddings to the catalogue (weeks 2–3).

Revision ID: 20261221_0004
Revises: 20261208_0003
"""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "20261221_0004"
down_revision = "20261208_0003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.add_column("stamps", sa.Column("embedding", Vector(384), nullable=True))


def downgrade():
    op.drop_column("stamps", "embedding")
    # The extension may be shared with other tables: never drop it here.
