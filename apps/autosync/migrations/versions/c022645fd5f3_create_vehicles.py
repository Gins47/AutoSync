"""create vehicles

Revision ID: c022645fd5f3
Revises: 129278f44d9e
Create Date: 2026-12-05 22:51:23.741780

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'c022645fd5f3'
down_revision: str | Sequence[str] | None = '129278f44d9e'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "vehicles",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("vin", sa.Text(), nullable=False),
        sa.Column("manufacturer", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("model_year", sa.Integer(), nullable=False),
        sa.Column("vehicle_type", sa.Text(), nullable=False),
        sa.Column("first_registration", sa.Date(), nullable=True),
        sa.Column("mileage_km", sa.Integer(), nullable=False),
        sa.Column("fuel_type", sa.Text(), nullable=False),
        sa.Column("transmission", sa.Text(), nullable=False),
        sa.CheckConstraint("mileage_km >= 0", name="ck_vehicles_mileage_nonnegative"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("vehicles")
