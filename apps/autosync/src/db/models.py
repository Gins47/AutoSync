"""Database models for providers, dealers, and vehicles."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class Provider(Base):
    __tablename__ = "providers"
    __table_args__ = (
        CheckConstraint("length(trim(code)) > 0", name="ck_providers_code_nonempty"),
        CheckConstraint("length(trim(name)) > 0", name="ck_providers_name_nonempty"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False)
    config: Mapped[dict] = mapped_column(JSONB, nullable=False)


class Dealer(Base):
    __tablename__ = "dealers"
    __table_args__ = (
        UniqueConstraint(
            "provider_id", "external_id", name="uq_dealers_provider_external"
        ),
        UniqueConstraint("provider_id", "id", name="uq_dealers_provider_id"),
        CheckConstraint(
            "length(trim(external_id)) > 0", name="ck_dealers_external_nonempty"
        ),
        CheckConstraint("length(trim(name)) > 0", name="ck_dealers_name_nonempty"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("providers.id", ondelete="RESTRICT"), nullable=False
    )
    external_id: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)


class Vehicle(Base):
    __tablename__ = "vehicles"
    __table_args__ = (
        CheckConstraint("mileage_km >= 0", name="ck_vehicles_mileage_nonnegative"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    vin: Mapped[str] = mapped_column(Text, nullable=False)
    manufacturer: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    model_year: Mapped[int] = mapped_column(Integer, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(Text, nullable=False)
    first_registration: Mapped[date | None] = mapped_column(Date, nullable=True)
    mileage_km: Mapped[int] = mapped_column(Integer, nullable=False)
    fuel_type: Mapped[str] = mapped_column(Text, nullable=False)
    transmission: Mapped[str] = mapped_column(Text, nullable=False)


class SyncRun(Base):
    __tablename__ = "sync_runs"
    __table_args__ = (
        UniqueConstraint("provider_id", "id", name="uq_sync_runs_provider_id"),
        CheckConstraint(
            "status IN ('CREATED', 'IN_PROGRESS', 'COMPLETE', 'FAILED')",
            name="ck_sync_runs_status",
        ),
        CheckConstraint("retry_count >= 0", name="ck_sync_runs_retry_nonnegative"),
        CheckConstraint(
            "inserted_count >= 0 AND updated_count >= 0 AND unchanged_count >= 0 AND invalid_count >= 0",
            name="ck_sync_runs_counts_nonnegative",
        ),
        CheckConstraint(
            "(ownership_token IS NULL) = (ownership_expires_at IS NULL)",
            name="ck_sync_runs_ownership_pair",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    provider_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("providers.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="CREATED")
    retry_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    inserted_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    updated_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    unchanged_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    invalid_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ownership_token: Mapped[UUID | None] = mapped_column(Uuid)
    ownership_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )


class ProviderListing(Base):
    __tablename__ = "provider_listings"
    __table_args__ = (
        UniqueConstraint(
            "provider_id", "external_id", name="uq_listings_provider_external"
        ),
        UniqueConstraint("provider_id", "id", name="uq_listings_provider_id"),
        ForeignKeyConstraint(
            ["provider_id", "dealer_id"],
            ["dealers.provider_id", "dealers.id"],
            name="fk_listings_provider_dealer",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["provider_id", "last_seen_run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_listings_provider_run",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "length(trim(external_id)) > 0", name="ck_listings_external_nonempty"
        ),
        CheckConstraint("price_cents >= 0", name="ck_listings_price_nonnegative"),
        CheckConstraint(
            "availability IN ('AVAILABLE', 'RESERVED', 'SOLD')",
            name="ck_listings_availability",
        ),
        CheckConstraint(
            "(latitude IS NULL AND longitude IS NULL) OR "
            "(latitude IS NOT NULL AND longitude IS NOT NULL AND "
            "latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)",
            name="ck_listings_coordinates",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("providers.id", ondelete="RESTRICT")
    )
    external_id: Mapped[str] = mapped_column(Text, nullable=False)
    vehicle_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("vehicles.id", ondelete="RESTRICT"), unique=True
    )
    dealer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    last_seen_run_id: Mapped[UUID | None] = mapped_column(Uuid)
    price_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(Text, nullable=False)
    availability: Mapped[str] = mapped_column(Text, nullable=False)
    provider_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    city: Mapped[str] = mapped_column(Text, nullable=False)
    postal_code: Mapped[str] = mapped_column(Text, nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    country_code: Mapped[str] = mapped_column(Text, nullable=False)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))


class SyncRunListing(Base):
    __tablename__ = "sync_run_listings"
    __table_args__ = (
        ForeignKeyConstraint(
            ["provider_id", "run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_run_listings_provider_run",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["provider_id", "listing_id"],
            ["provider_listings.provider_id", "provider_listings.id"],
            name="fk_run_listings_provider_listing",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "outcome IN ('INSERTED', 'UPDATED', 'UNCHANGED')",
            name="ck_run_listings_outcome",
        ),
    )

    run_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    listing_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    provider_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class SyncError(Base):
    __tablename__ = "sync_errors"
    __table_args__ = (
        CheckConstraint(
            "length(trim(category)) > 0", name="ck_sync_errors_category_nonempty"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    run_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("sync_runs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    external_listing_id: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[str | None] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class OperationKey(Base):
    __tablename__ = "operation_keys"
    __table_args__ = (
        UniqueConstraint(
            "provider_id", "operation_type", "key", name="uq_operation_keys_scope"
        ),
        ForeignKeyConstraint(
            ["provider_id", "run_id"],
            ["sync_runs.provider_id", "sync_runs.id"],
            name="fk_operation_keys_provider_run",
            ondelete="RESTRICT",
        ),
        CheckConstraint("length(trim(key)) > 0", name="ck_operation_keys_key_nonempty"),
        CheckConstraint(
            "length(trim(operation_type)) > 0", name="ck_operation_keys_type_nonempty"
        ),
        CheckConstraint(
            "length(trim(request_fingerprint)) > 0",
            name="ck_operation_keys_fingerprint_nonempty",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    provider_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    operation_type: Mapped[str] = mapped_column(Text, nullable=False)
    key: Mapped[str] = mapped_column(Text, nullable=False)
    request_fingerprint: Mapped[str] = mapped_column(Text, nullable=False)
    run_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
