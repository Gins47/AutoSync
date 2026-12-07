"""create sync run listings

Revision ID: f0c72e11f66a
Revises: e2d90daf24a6
Create Date: 2026-12-07 21:39:42.842152

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f0c72e11f66a"
down_revision: str | Sequence[str] | None = "e2d90daf24a6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint(
        "uq_listings_provider_id", "provider_listings", ["provider_id", "id"]
    )
    op.create_table(
        "sync_run_listings",
        sa.Column("run_id", sa.Uuid(), primary_key=True),
        sa.Column("listing_id", sa.BigInteger(), primary_key=True),
        sa.Column("provider_id", sa.BigInteger(), nullable=False),
        sa.Column("outcome", sa.Text(), nullable=False),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["provider_id", "run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_run_listings_provider_run",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provider_id", "listing_id"],
            ["provider_listings.provider_id", "provider_listings.id"],
            name="fk_run_listings_provider_listing",
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "outcome IN ('INSERTED', 'UPDATED', 'UNCHANGED')",
            name="ck_run_listings_outcome",
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("sync_run_listings")
    op.drop_constraint("uq_listings_provider_id", "provider_listings", type_="unique")
