"""Buyer enquiries, viewings and reports of suspicious listings."""

import uuid
from datetime import date, datetime

from sqlalchemy import ARRAY, CHAR, BigInteger, DateTime, ForeignKey, Identity, Index, func, text
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class Enquiry(Base):
    """A buyer's interest in one property. introduced_at is KWELI's evidence of the introduction."""

    __tablename__ = "enquiries"
    __table_args__ = (
        Index("ix_enquiries_buyer", "buyer_user_id", text("created_at DESC")),
        Index("ix_enquiries_email", "buyer_email"),
        Index(
            "ix_enquiries_follow_up",
            "next_follow_up_on",
            postgresql_where=text("status NOT IN ('won', 'lost', 'spam')"),
        ),
        Index("ix_enquiries_property", "property_id", text("created_at DESC")),
        Index("ix_enquiries_seller", "seller_id", text("created_at DESC")),
    )

    id: Mapped[UuidKey]
    reference: Mapped[str] = mapped_column(
        unique=True, server_default=text("'KW-ENQ-' || lpad(nextval('enquiry_ref_seq')::text, 6, '0')")
    )
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id"))
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    buyer_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    buyer_name: Mapped[str]
    buyer_email: Mapped[str] = mapped_column(CITEXT)
    buyer_phone: Mapped[str | None]
    buyer_country_code: Mapped[str | None] = mapped_column(CHAR(2))
    message: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=text("'new'"))
    introduced_at: Mapped[datetime | None]
    source: Mapped[str | None]
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    next_follow_up_on: Mapped[date | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class EnquiryStatusHistory(Base):
    """Written by a trigger on every status change."""

    __tablename__ = "enquiry_status_history"
    __table_args__ = (Index("ix_enquiry_history", "enquiry_id", "changed_at"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    enquiry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("enquiries.id", ondelete="CASCADE"))
    from_status: Mapped[str | None]
    to_status: Mapped[str]
    reason: Mapped[str | None]
    changed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ViewingRequest(Base):
    """Viewings asked for through an enquiry."""

    __tablename__ = "viewing_requests"
    __table_args__ = (Index("ix_viewings_enquiry", "enquiry_id"),)

    id: Mapped[UuidKey]
    enquiry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("enquiries.id", ondelete="CASCADE"))
    viewing_type: Mapped[str]
    proposed_times: Mapped[list[datetime]] = mapped_column(ARRAY(DateTime(timezone=True)))
    confirmed_time: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(server_default=text("'requested'"))
    outcome_notes: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class ListingReport(Base):
    """Public reports of suspicious listings. Management reports are views, not rows here."""

    __tablename__ = "reports"
    __table_args__ = (
        Index("ix_reports_open", "created_at", postgresql_where=text("status IN ('open', 'investigating')")),
    )

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id"))
    reporter_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reporter_email: Mapped[str | None] = mapped_column(CITEXT)
    reason: Mapped[str]
    details: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default=text("'open'"))
    handled_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    resolution: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    resolved_at: Mapped[datetime | None]
