"""add index on stamp price

Revision ID: 20261208_0003
Revises: d3f9a1c7b5e2
Create Date: 2026-12-08
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "20261208_0003"
down_revision = "d3f9a1c7b5e2"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("ix_stamps_price", "stamps", ["price"])


def downgrade() -> None:
    op.drop_index("ix_stamps_price", table_name="stamps")