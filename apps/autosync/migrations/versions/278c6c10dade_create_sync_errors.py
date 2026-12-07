"""create sync errors

Revision ID: 278c6c10dade
Revises: f0c72e11f66a
Create Date: 2026-12-07 21:46:38.433018

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "278c6c10dade"
down_revision: str | Sequence[str] | None = "f0c72e11f66a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "sync_errors",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "run_id",
            sa.Uuid(),
            sa.ForeignKey("sync_runs.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("external_listing_id", sa.Text(), nullable=True),
        sa.Column("category", sa.Text(), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "length(trim(category)) > 0", name="ck_sync_errors_category_nonempty"
        ),
    )
    op.create_index("ix_sync_errors_run_id", "sync_errors", ["run_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_sync_errors_run_id", table_name="sync_errors")
    op.drop_table("sync_errors")
