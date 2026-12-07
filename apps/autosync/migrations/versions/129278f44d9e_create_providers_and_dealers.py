"""create providers and dealers

Revision ID: 129278f44d9e
Revises:
Create Date: 2026-12-05 22:39:25.038595

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "129278f44d9e"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "providers",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("code", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("config", postgresql.JSONB(), nullable=False),
        sa.CheckConstraint("length(trim(code)) > 0", name="ck_providers_code_nonempty"),
        sa.CheckConstraint("length(trim(name)) > 0", name="ck_providers_name_nonempty"),
    )
    op.create_table(
        "dealers",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "provider_id",
            sa.BigInteger(),
            sa.ForeignKey("providers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.UniqueConstraint(
            "provider_id", "external_id", name="uq_dealers_provider_external"
        ),
        sa.CheckConstraint(
            "length(trim(external_id)) > 0", name="ck_dealers_external_nonempty"
        ),
        sa.CheckConstraint("length(trim(name)) > 0", name="ck_dealers_name_nonempty"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("dealers")
    op.drop_table("providers")
