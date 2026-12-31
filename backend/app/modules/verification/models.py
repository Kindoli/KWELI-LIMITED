"""Checks on sellers and properties, and the partners who help."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import ForeignKey, Index, Numeric, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class SellerVerificationRecord(Base):
    """Checks on the seller. Deliberately separate from property checks."""

    __tablename__ = "seller_verification_records"
    __table_args__ = (
        Index(
            "ix_seller_verif_current", "seller_id", "valid_until", postgresql_where=text("status = 'passed'")
        ),
        Index(
            "ix_seller_verif_queue", "created_at", postgresql_where=text("status IN ('pending', 'in_review')")
        ),
    )

    id: Mapped[UuidKey]
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id"))
    status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    submitted_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    performed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    performed_at: Mapped[datetime | None]
    scope_checked: Mapped[str | None]
    result_notes: Mapped[str | None]
    limitations: Mapped[str | None]
    valid_until: Mapped[date | None]
    revoked_at: Mapped[datetime | None]
    revoked_reason: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class PartnerOrganisation(Base):
    """External professionals. Empty until real partners are engaged."""

    __tablename__ = "partner_organisations"

    id: Mapped[UuidKey]
    name: Mapped[str]
    profession: Mapped[str]
    registration_body: Mapped[str | None]
    registration_number: Mapped[str | None]
    is_active: Mapped[bool] = mapped_column(server_default=text("false"))
    created_at: Mapped[CreatedAt]


class PartnerMember(Base):
    """Users who work for a partner."""

    __tablename__ = "partner_members"

    partner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("partner_organisations.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)


class VerificationRecord(Base):
    """Checks on a property: who, what, when, result, limits and expiry."""

    __tablename__ = "verification_records"
    __table_args__ = (
        Index(
            "ix_verif_assigned", "assigned_to", postgresql_where=text("status IN ('assigned', 'in_review')")
        ),
        Index(
            "ix_verif_current",
            "property_id",
            "check_type",
            "valid_until",
            postgresql_where=text("status = 'passed'"),
        ),
    )

    id: Mapped[UuidKey]
    property_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("properties.id"))
    check_type: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    requested_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    partner_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("partner_organisations.id"))
    performed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    performed_at: Mapped[datetime | None]
    accepted_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    registry_search_date: Mapped[date | None]
    scope_checked: Mapped[str | None]
    result_notes: Mapped[str | None]
    public_summary: Mapped[str | None]
    limitations: Mapped[str | None]
    has_open_red_flag: Mapped[bool] = mapped_column(server_default=text("false"))
    valid_until: Mapped[date | None]
    revoked_at: Mapped[datetime | None]
    revoked_reason: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class VerificationChecklist(Base):
    """Checklist items copied into each check when it starts, so later template changes do not alter
    history.
    """

    __tablename__ = "verification_checklists"
    __table_args__ = (
        Index("ix_checklists_seller_verif", "seller_verification_id"),
        Index("ix_checklists_verif", "verification_id"),
    )

    id: Mapped[UuidKey]
    verification_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("verification_records.id", ondelete="CASCADE")
    )
    seller_verification_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("seller_verification_records.id", ondelete="CASCADE")
    )
    item_code: Mapped[str]
    item_text: Mapped[str]
    is_mandatory: Mapped[bool] = mapped_column(server_default=text("true"))
    outcome: Mapped[str] = mapped_column(server_default=text("'pending'"))
    notes: Mapped[str | None]
    completed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    completed_at: Mapped[datetime | None]


class VerificationDocument(Base):
    """Evidence relied on by a check: an uploaded document or new evidence."""

    __tablename__ = "verification_documents"
    __table_args__ = (Index("ix_verif_docs_verif", "verification_id"),)

    id: Mapped[UuidKey]
    verification_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("verification_records.id", ondelete="CASCADE")
    )
    seller_verification_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("seller_verification_records.id", ondelete="CASCADE")
    )
    property_document_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("property_documents.id", ondelete="RESTRICT")
    )
    seller_document_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("seller_documents.id", ondelete="RESTRICT")
    )
    evidence_blob_key: Mapped[str | None]
    description: Mapped[str]
    added_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]


class InspectionRecord(Base):
    """Site-visit findings, one per inspection check."""

    __tablename__ = "inspection_records"

    verification_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("verification_records.id", ondelete="CASCADE"), primary_key=True
    )
    inspected_on: Mapped[date]
    inspector_name: Mapped[str]
    inspector_registration: Mapped[str | None]
    measured_latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    measured_longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    location_matches: Mapped[bool]
    occupants_observed: Mapped[bool]
    boundary_marks_seen: Mapped[bool | None]
    access_notes: Mapped[str | None]
    condition_notes: Mapped[str | None]
    neighbours_consulted: Mapped[bool] = mapped_column(server_default=text("false"))
