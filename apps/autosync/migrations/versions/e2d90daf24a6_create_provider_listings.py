"""create provider listings

Revision ID: e2d90daf24a6
Revises: 37213f8a4946
Create Date: 2026-12-07 21:33:12.459952

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e2d90daf24a6"
down_revision: str | Sequence[str] | None = "37213f8a4946"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint(
        "uq_dealers_provider_id", "dealers", ["provider_id", "id"]
    )
    op.create_table("provider_listings", *listing_columns(), *listing_constraints())


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("provider_listings")
    op.drop_constraint("uq_dealers_provider_id", "dealers", type_="unique")


def listing_columns() -> list[sa.Column]:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "provider_id",
            sa.BigInteger(),
            sa.ForeignKey("providers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column(
            "vehicle_id",
            sa.BigInteger(),
            sa.ForeignKey("vehicles.id", ondelete="RESTRICT"),
            nullable=False,
            unique=True,
        ),
        sa.Column("dealer_id", sa.BigInteger(), nullable=False),
        sa.Column("last_seen_run_id", sa.Uuid(), nullable=True),
        sa.Column("price_cents", sa.BigInteger(), nullable=False),
        sa.Column("currency", sa.Text(), nullable=False),
        sa.Column("availability", sa.Text(), nullable=False),
        sa.Column("provider_updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "ingested_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        *[
            sa.Column(name, sa.Text(), nullable=False)
            for name in ("city", "postal_code", "state", "country_code")
        ],
        sa.Column("latitude", sa.Numeric(9, 6)),
        sa.Column("longitude", sa.Numeric(9, 6)),
    ]


def listing_constraints() -> list[sa.Constraint]:
    return [
        sa.UniqueConstraint(
            "provider_id", "external_id", name="uq_listings_provider_external"
        ),
        sa.ForeignKeyConstraint(
            ["provider_id", "dealer_id"],
            ["dealers.provider_id", "dealers.id"],
            name="fk_listings_provider_dealer",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["provider_id", "last_seen_run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_listings_provider_run",
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "length(trim(external_id)) > 0", name="ck_listings_external_nonempty"
        ),
        sa.CheckConstraint("price_cents >= 0", name="ck_listings_price_nonnegative"),
        sa.CheckConstraint(
            "availability IN ('AVAILABLE', 'RESERVED', 'SOLD')",
            name="ck_listings_availability",
        ),
        sa.CheckConstraint(
            "(latitude IS NULL AND longitude IS NULL) OR "
            "(latitude IS NOT NULL AND longitude IS NOT NULL AND "
            "latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)",
            name="ck_listings_coordinates",
        ),
    ]
