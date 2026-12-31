"""Audit log, support requests and operating settings."""

import uuid
from datetime import datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Any

from sqlalchemy import BigInteger, ForeignKey, Identity, Index, func, text
from sqlalchemy.dialects.postgresql import CITEXT, INET, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class AuditLog(Base):
    """Append-only record of sensitive actions.

    actor_user_id has no foreign key so history survives account deletion.
    """

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_actor", "actor_user_id", text("occurred_at DESC")),
        Index("ix_audit_entity", "entity_type", "entity_id", text("occurred_at DESC")),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    occurred_at: Mapped[datetime] = mapped_column(server_default=func.now())
    actor_user_id: Mapped[uuid.UUID | None]
    actor_role: Mapped[str | None]
    action: Mapped[str]
    entity_type: Mapped[str]
    entity_id: Mapped[str]
    before_data: Mapped[dict[str, Any] | None]
    after_data: Mapped[dict[str, Any] | None]
    reason: Mapped[str | None]
    ip: Mapped[IPv4Address | IPv6Address | None] = mapped_column(INET)
    request_id: Mapped[str | None]


class SupportRequest(Base):
    """Contact form and data-rights requests."""

    __tablename__ = "support_requests"
    __table_args__ = (Index("ix_support_open", "created_at", postgresql_where=text("status <> 'closed'")),)

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    name: Mapped[str]
    email: Mapped[str] = mapped_column(CITEXT)
    topic: Mapped[str]
    message: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=text("'open'"))
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[CreatedAt]
    closed_at: Mapped[datetime | None]


class PlatformSetting(Base):
    """Operating settings that staff may change without a release."""

    __tablename__ = "platform_settings"

    key: Mapped[str] = mapped_column(primary_key=True)
    value: Mapped[Any] = mapped_column(JSONB)
    description: Mapped[str]
    updated_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    updated_at: Mapped[UpdatedAt]
