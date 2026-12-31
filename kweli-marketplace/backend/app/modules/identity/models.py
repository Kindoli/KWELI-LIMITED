"""People, their roles, logins and consents."""

import uuid
from datetime import datetime
from ipaddress import IPv4Address, IPv6Address

from sqlalchemy import CHAR, ForeignKey, Index, SmallInteger, func, text
from sqlalchemy.dialects.postgresql import CITEXT, INET
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UpdatedAt, UuidKey


class User(Base):
    """Every person who can log in.

    country_code is where the person lives, so it may be any country and has no foreign key.
    """

    __tablename__ = "users"

    id: Mapped[UuidKey]
    email: Mapped[str] = mapped_column(CITEXT, unique=True)
    full_name: Mapped[str]
    phone: Mapped[str | None]
    password_hash: Mapped[str]
    country_code: Mapped[str | None] = mapped_column(CHAR(2))
    email_verified_at: Mapped[datetime | None]
    phone_verified_at: Mapped[datetime | None]
    mfa_secret_encrypted: Mapped[bytes | None]
    mfa_enabled_at: Mapped[datetime | None]
    wants_to_sell: Mapped[bool] = mapped_column(server_default=text("false"))
    status: Mapped[str] = mapped_column(server_default=text("'active'"))
    status_reason: Mapped[str | None]
    last_login_at: Mapped[datetime | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]


class UserRole(Base):
    """Roles held by each user. A user may hold several."""

    __tablename__ = "user_roles"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role: Mapped[str] = mapped_column(primary_key=True)
    granted_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    granted_at: Mapped[datetime] = mapped_column(server_default=func.now())


class UserSession(Base):
    """Server-side sessions. Only a SHA-256 hash of the cookie token is stored."""

    __tablename__ = "user_sessions"
    __table_args__ = (Index("ix_user_sessions_user", "user_id", postgresql_where=text("revoked_at IS NULL")),)

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    token_hash: Mapped[bytes] = mapped_column(unique=True)
    mfa_passed: Mapped[bool] = mapped_column(server_default=text("false"))
    ip: Mapped[IPv4Address | IPv6Address | None] = mapped_column(INET)
    user_agent: Mapped[str | None]
    created_at: Mapped[CreatedAt]
    last_seen_at: Mapped[datetime] = mapped_column(server_default=func.now())
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]


class UserToken(Base):
    """Single-use links and one-time codes."""

    __tablename__ = "user_tokens"
    __table_args__ = (
        Index("ix_user_tokens_lookup", "user_id", "purpose", postgresql_where=text("used_at IS NULL")),
    )

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    purpose: Mapped[str]
    token_hash: Mapped[bytes]
    attempts: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    expires_at: Mapped[datetime]
    used_at: Mapped[datetime | None]
    created_at: Mapped[CreatedAt]


class ConsentRecord(Base):
    """Evidence of what a person accepted, which version, and when."""

    __tablename__ = "consent_records"

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    email: Mapped[str | None] = mapped_column(CITEXT)
    purpose: Mapped[str]
    document_version: Mapped[str]
    granted: Mapped[bool]
    recorded_at: Mapped[datetime] = mapped_column(server_default=func.now())


class RateLimitCounter(Base):
    """Counts login, code and enquiry attempts. Addresses are hashed. Rows older than a day are deleted."""

    __tablename__ = "rate_limit_counters"
    __table_args__ = ({"prefixes": ["UNLOGGED"]},)

    bucket: Mapped[str] = mapped_column(primary_key=True)
    window_start: Mapped[datetime] = mapped_column(primary_key=True)
    hits: Mapped[int] = mapped_column(server_default=text("1"))
