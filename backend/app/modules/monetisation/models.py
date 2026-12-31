"""Commission, sales, promotions, invoices and payments."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import CHAR, ForeignKey, Index, Numeric, SmallInteger, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class CommissionAgreement(Base):
    """Signed terms. property_id empty means the terms cover all of the seller's listings."""

    __tablename__ = "commission_agreements"
    __table_args__ = (Index("ix_agreements_seller", "seller_id", "status"),)

    id: Mapped[UuidKey]
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    property_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("properties.id"))
    commission_type: Mapped[str]
    percentage: Mapped[Decimal | None] = mapped_column(Numeric(6, 3))
    fixed_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    minimum_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(
        CHAR(3), ForeignKey("currencies.code"), server_default=text("'UGX'")
    )
    due_event: Mapped[str]
    introduction_months: Mapped[int] = mapped_column(SmallInteger, server_default=text("12"))
    tax_inclusive: Mapped[bool] = mapped_column(server_default=text("false"))
    signed_document_key: Mapped[str | None]
    signed_on: Mapped[date | None]
    starts_on: Mapped[date]
    ends_on: Mapped[date | None]
    status: Mapped[str] = mapped_column(server_default=text("'draft'"))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class Transaction(Base):
    """A sale in progress or finished between buyer and seller.

    KWELI records it and holds none of the money.
    """

    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_transactions_property", "property_id"),
        Index(
            "ux_transactions_one_live",
            "property_id",
            unique=True,
            postgresql_where=text("status <> 'fell_through'"),
        ),
    )

    id: Mapped[UuidKey]
    reference: Mapped[str] = mapped_column(
        unique=True, server_default=text("'KW-T-' || lpad(nextval('transaction_ref_seq')::text, 6, '0')")
    )
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id"))
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    enquiry_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("enquiries.id"))
    commission_agreement_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("commission_agreements.id"))
    status: Mapped[str] = mapped_column(server_default=text("'in_progress'"))
    expected_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    sale_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(
        CHAR(3), ForeignKey("currencies.code"), server_default=text("'UGX'")
    )
    agreement_signed_on: Mapped[date | None]
    completed_on: Mapped[date | None]
    outcome_notes: Mapped[str | None]
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class CommissionRecord(Base):
    """Commission for one transaction. terms_snapshot freezes the terms used."""

    __tablename__ = "commission_records"
    __table_args__ = (
        Index("ix_commissions_open", "due_on", postgresql_where=text("status IN ('due', 'part_paid')")),
    )

    id: Mapped[UuidKey]
    transaction_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("transactions.id"), unique=True)
    commission_agreement_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("commission_agreements.id"))
    terms_snapshot: Mapped[dict[str, Any]]
    expected_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    due_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(CHAR(3), ForeignKey("currencies.code"))
    status: Mapped[str] = mapped_column(server_default=text("'expected'"))
    due_on: Mapped[date | None]
    notes: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class FeaturedListing(Base):
    """Paid promotion periods. Has no link to verification."""

    __tablename__ = "featured_listings"
    __table_args__ = (
        Index("ix_featured_active", "ends_at", postgresql_where=text("status = 'active'")),
        Index(
            "ux_featured_one_active", "property_id", unique=True, postgresql_where=text("status = 'active'")
        ),
    )

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id"))
    requested_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    agreed_price: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(
        CHAR(3), ForeignKey("currencies.code"), server_default=text("'UGX'")
    )
    status: Mapped[str] = mapped_column(server_default=text("'requested'"))
    payment_waiver_reason: Mapped[str | None]
    activated_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class Invoice(Base):
    """Invoice register. fiscal_reference holds a tax-authority number if one applies."""

    __tablename__ = "invoices"

    id: Mapped[UuidKey]
    invoice_number: Mapped[str] = mapped_column(unique=True)
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    commission_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("commission_records.id"))
    featured_listing_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("featured_listings.id"))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), server_default=text("0"))
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), server_default=text("0"))
    total: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(CHAR(3), ForeignKey("currencies.code"))
    fiscal_reference: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default=text("'draft'"))
    issued_on: Mapped[date | None]
    due_on: Mapped[date | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class PaymentRecord(Base):
    """Money paid to KWELI for commission or promotion. Never purchase money."""

    __tablename__ = "payment_records"
    __table_args__ = (
        Index("ix_payments_commission", "commission_record_id"),
        Index("ix_payments_featured", "featured_listing_id"),
        Index(
            "ux_payments_provider_ref",
            "provider",
            "provider_reference",
            unique=True,
            postgresql_where=text("provider_reference IS NOT NULL"),
        ),
    )

    id: Mapped[UuidKey]
    commission_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("commission_records.id"))
    featured_listing_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("featured_listings.id"))
    invoice_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("invoices.id"))
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    currency: Mapped[str] = mapped_column(CHAR(3), ForeignKey("currencies.code"))
    method: Mapped[str]
    provider: Mapped[str] = mapped_column(server_default=text("'manual'"))
    provider_reference: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    paid_at: Mapped[datetime | None]
    confirmed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    confirmed_at: Mapped[datetime | None]
    evidence_blob_key: Mapped[str | None]
    created_at: Mapped[CreatedAt]
