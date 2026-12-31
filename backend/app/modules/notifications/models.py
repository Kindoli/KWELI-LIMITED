"""Messages waiting to be sent, and the in-app inbox."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import ForeignKey, Index, SmallInteger, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UuidKey


class Notification(Base):
    """Outgoing messages and the in-app inbox. Doubles as a queue, so no message broker is needed."""

    __tablename__ = "notifications"
    __table_args__ = (
        Index(
            "ix_notifications_inbox",
            "user_id",
            text("created_at DESC"),
            postgresql_where=text("channel = 'in_app'"),
        ),
        Index("ix_notifications_queue", "next_attempt_at", postgresql_where=text("status = 'queued'")),
    )

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    recipient: Mapped[str | None]
    channel: Mapped[str]
    template: Mapped[str]
    payload: Mapped[dict[str, Any]] = mapped_column(server_default=text("'{}'"))
    status: Mapped[str] = mapped_column(server_default=text("'queued'"))
    attempts: Mapped[int] = mapped_column(SmallInteger, server_default=text("0"))
    next_attempt_at: Mapped[datetime] = mapped_column(server_default=func.now())
    sent_at: Mapped[datetime | None]
    read_at: Mapped[datetime | None]
    last_error: Mapped[str | None]
    created_at: Mapped[CreatedAt]
