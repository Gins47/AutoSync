"""create operation keys

Revision ID: 52321d3b8181
Revises: 278c6c10dade
Create Date: 2026-12-07 22:12:33.716280

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "52321d3b8181"
down_revision: str | Sequence[str] | None = "278c6c10dade"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "operation_keys",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("provider_id", sa.BigInteger(), nullable=False),
        sa.Column("operation_type", sa.Text(), nullable=False),
        sa.Column("key", sa.Text(), nullable=False),
        sa.Column("request_fingerprint", sa.Text(), nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "provider_id", "operation_type", "key", name="uq_operation_keys_scope"
        ),
        sa.ForeignKeyConstraint(
            ["provider_id", "run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_operation_keys_provider_run",
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "length(trim(key)) > 0", name="ck_operation_keys_key_nonempty"
        ),
        sa.CheckConstraint(
            "length(trim(operation_type)) > 0", name="ck_operation_keys_type_nonempty"
        ),
        sa.CheckConstraint(
            "length(trim(request_fingerprint)) > 0",
            name="ck_operation_keys_fingerprint_nonempty",
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("operation_keys")
