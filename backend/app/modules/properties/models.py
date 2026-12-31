"""Listings and everything attached to them."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    BigInteger,
    Computed,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    SmallInteger,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey

SEARCH_VECTOR = """
setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
setweight(to_tsvector('simple', coalesce(location_label, '')), 'A') ||
setweight(to_tsvector('english', coalesce(description, '')), 'B')
"""


class PropertyCategory(Base):
    """Land and home categories. kind decides which fields a listing needs."""

    __tablename__ = "property_categories"

    code: Mapped[str] = mapped_column(primary_key=True)
    parent_code: Mapped[str | None] = mapped_column(ForeignKey("property_categories.code"))
    name: Mapped[str]
    kind: Mapped[str]
    sort_order: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))


class Property(Base):
    """Land and homes for sale. Contains no vehicle attributes."""

    __tablename__ = "properties"
    __table_args__ = (
        Index("ix_properties_expiry", "expires_at", postgresql_where=text("status = 'published'")),
        Index(
            "ix_properties_newest",
            text("published_at DESC"),
            "id",
            postgresql_where=text("status = 'published'"),
        ),
        Index("ix_properties_price", "category_code", "price", postgresql_where=text("status = 'published'")),
        Index("ix_properties_queue", "updated_at", postgresql_where=text("status = 'submitted'")),
        Index("ix_properties_search", "search_vector", postgresql_using="gin"),
        Index("ix_properties_seller", "seller_id", "status"),
        Index(
            "ix_properties_title_trgm",
            "title",
            postgresql_using="gin",
            postgresql_ops={"title": "gin_trgm_ops"},
        ),
    )

    id: Mapped[UuidKey]
    reference: Mapped[str] = mapped_column(
        unique=True, server_default=text("'KW-P-' || lpad(nextval('property_ref_seq')::text, 6, '0')")
    )
    slug: Mapped[str | None] = mapped_column(unique=True)
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    assigned_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    category_code: Mapped[str] = mapped_column(ForeignKey("property_categories.code"))
    status: Mapped[str] = mapped_column(server_default=text("'draft'"))
    title: Mapped[str | None]
    description: Mapped[str | None]
    location_label: Mapped[str | None]
    price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(
        CHAR(3), ForeignKey("currencies.code"), server_default=text("'UGX'")
    )
    reviewed_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    is_negotiable: Mapped[bool] = mapped_column(server_default=text("false"))
    tenure: Mapped[str | None]
    lease_years_remaining: Mapped[int | None] = mapped_column(SmallInteger)
    land_size_sqm: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    land_size_unit: Mapped[str | None]
    bedrooms: Mapped[int | None] = mapped_column(SmallInteger)
    bathrooms: Mapped[int | None] = mapped_column(SmallInteger)
    floor_area_sqm: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    year_built: Mapped[int | None] = mapped_column(SmallInteger)
    condition: Mapped[str | None]
    is_luxury: Mapped[bool] = mapped_column(server_default=text("false"))
    has_title: Mapped[bool | None]
    title_reference_encrypted: Mapped[bytes | None]
    no_title_reason: Mapped[str | None]
    has_encumbrances: Mapped[bool | None]
    encumbrance_details: Mapped[str | None]
    has_occupants: Mapped[bool | None]
    occupant_details: Mapped[str | None]
    commission_waiver_reason: Mapped[str | None]
    commission_waived_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    staff_hold: Mapped[bool] = mapped_column(server_default=text("false"))
    published_at: Mapped[datetime | None]
    expires_at: Mapped[datetime | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]
    search_vector: Mapped[str | None] = mapped_column(TSVECTOR, Computed(SEARCH_VECTOR, persisted=True))


class PropertyLocation(Base):
    """Exact position is private. The public pair is offset unless the seller allows the exact point."""

    __tablename__ = "property_locations"
    __table_args__ = (Index("ix_property_locations_district", "district_id", "location_id"),)

    property_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"), primary_key=True
    )
    location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id"))
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"))
    address_private: Mapped[str | None]
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    show_exact: Mapped[bool] = mapped_column(server_default=text("false"))
    public_latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    public_longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))


class PropertyImage(Base):
    """Listing photographs. Re-encoded on upload, which removes hidden location data."""

    __tablename__ = "property_images"
    __table_args__ = (
        Index("ix_property_images_property", "property_id", "sort_order"),
        Index("ux_property_images_cover", "property_id", unique=True, postgresql_where=text("is_cover")),
    )

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"))
    blob_key: Mapped[str] = mapped_column(unique=True)
    alt_text: Mapped[str | None]
    width: Mapped[int]
    height: Mapped[int]
    sort_order: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    is_cover: Mapped[bool] = mapped_column(server_default=text("false"))
    processing_status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]


class PropertyDocument(Base):
    """Private supporting documents. Only their type is ever shown publicly."""

    __tablename__ = "property_documents"
    __table_args__ = (Index("ix_property_documents_property", "property_id"),)

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"))
    document_type: Mapped[str]
    blob_key: Mapped[str] = mapped_column(unique=True)
    original_filename: Mapped[str]
    content_type: Mapped[str]
    size_bytes: Mapped[int]
    sha256: Mapped[bytes]
    scan_status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]
    delete_after: Mapped[date | None]


class Amenity(Base):
    """Fixed list of amenities used as filters."""

    __tablename__ = "amenities"

    code: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    applies_to: Mapped[str]


class PropertyAmenity(Base):
    """Amenities a property has."""

    __tablename__ = "property_amenities"
    __table_args__ = (Index("ix_property_amenities_amenity", "amenity_code", "property_id"),)

    property_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"), primary_key=True
    )
    amenity_code: Mapped[str] = mapped_column(ForeignKey("amenities.code"), primary_key=True)


class PropertyFeature(Base):
    """Free descriptive facts, for example "Ceiling height: 3.2 m". Not used for filtering."""

    __tablename__ = "property_features"
    __table_args__ = (UniqueConstraint("property_id", "label"),)

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"))
    label: Mapped[str]
    value: Mapped[str]
    sort_order: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))


class PropertyStatusHistory(Base):
    """Written by a trigger on every status change."""

    __tablename__ = "property_status_history"
    __table_args__ = (Index("ix_property_history", "property_id", "changed_at"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"))
    from_status: Mapped[str | None]
    to_status: Mapped[str]
    reason: Mapped[str | None]
    changed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class PropertyView(Base):
    """Raw views, kept 90 days.

    visitor_hash uses a salt that changes daily, so people cannot be followed over time.
    """

    __tablename__ = "property_views"
    __table_args__ = (
        Index("ix_property_views_property", "property_id", "viewed_at"),
        Index("ix_property_views_time", "viewed_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"))
    viewed_at: Mapped[datetime] = mapped_column(server_default=func.now())
    visitor_hash: Mapped[bytes]
    source: Mapped[str | None]
    was_featured: Mapped[bool] = mapped_column(server_default=text("false"))


class PropertyViewDaily(Base):
    """Daily totals kept permanently for reports."""

    __tablename__ = "property_view_daily"

    property_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"), primary_key=True
    )
    day: Mapped[date] = mapped_column(primary_key=True)
    views: Mapped[int]
    visitors: Mapped[int]
    featured_views: Mapped[int] = mapped_column(server_default=text("0"))
