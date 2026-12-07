"""create sync runs

Revision ID: 37213f8a4946
Revises: c022645fd5f3
Create Date: 2026-12-05 22:58:03.282784

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "37213f8a4946"
down_revision: str | Sequence[str] | None = "c022645fd5f3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def count_columns() -> list[sa.Column]:
    return [
        sa.Column(name, sa.Integer(), nullable=False, server_default=sa.text("0"))
        for name in (
            "retry_count", "inserted_count", "updated_count", "unchanged_count", "invalid_count"
        )
    ]


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "sync_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "provider_id",
            sa.BigInteger(),
            sa.ForeignKey("providers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("status", sa.Text(), nullable=False, server_default="CREATED"),
        *count_columns(),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("ownership_token", sa.Uuid()),
        sa.Column("ownership_expires_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("provider_id", "id", name="uq_sync_runs_provider_id"),
        sa.CheckConstraint(
            "status IN ('CREATED', 'IN_PROGRESS', 'COMPLETE', 'FAILED')",
            name="ck_sync_runs_status",
        ),
        sa.CheckConstraint("retry_count >= 0", name="ck_sync_runs_retry_nonnegative"),
        sa.CheckConstraint(
            "inserted_count >= 0 AND updated_count >= 0 AND unchanged_count >= 0 AND invalid_count >= 0",
            name="ck_sync_runs_counts_nonnegative",
        ),
        sa.CheckConstraint(
            "(ownership_token IS NULL) = (ownership_expires_at IS NULL)",
            name="ck_sync_runs_ownership_pair",
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("sync_runs")
