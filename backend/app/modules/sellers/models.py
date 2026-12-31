"""Sellers, their team members and private documents."""

import uuid
from datetime import date, datetime

from sqlalchemy import CHAR, ForeignKey, Index, func, text
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class SellerProfile(Base):
    """The selling party: a person or a business.

    Public fields are display_name, slug, category, bio and logo only.
    """

    __tablename__ = "seller_profiles"

    id: Mapped[UuidKey]
    category: Mapped[str]
    display_name: Mapped[str]
    slug: Mapped[str] = mapped_column(unique=True)
    legal_name: Mapped[str]
    registration_number: Mapped[str | None]
    tax_identifier: Mapped[str | None]
    licence_number: Mapped[str | None]
    licence_authority: Mapped[str | None]
    licence_expires_on: Mapped[date | None]
    country_code: Mapped[str] = mapped_column(CHAR(2), ForeignKey("countries.code"))
    bio: Mapped[str | None]
    logo_blob_key: Mapped[str | None]
    contact_email: Mapped[str] = mapped_column(CITEXT)
    contact_phone: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=text("'active'"))
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class SellerMember(Base):
    """Who may act for a seller. Agents manage only listings assigned to them."""

    __tablename__ = "seller_members"
    __table_args__ = (Index("ix_seller_members_user", "user_id"),)

    seller_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("seller_profiles.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    permission: Mapped[str]
    added_at: Mapped[datetime] = mapped_column(server_default=func.now())


class SellerDocument(Base):
    """Private identity and business documents. Never public."""

    __tablename__ = "seller_documents"
    __table_args__ = (Index("ix_seller_documents_seller", "seller_id"),)

    id: Mapped[UuidKey]
    seller_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("seller_profiles.id", ondelete="CASCADE"))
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
