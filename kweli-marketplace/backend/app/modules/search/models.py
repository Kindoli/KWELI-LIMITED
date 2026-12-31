"""What a buyer saves."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import ForeignKey, Index, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAt, UuidKey


class Favourite(Base):
    """Saved properties."""

    __tablename__ = "favourites"
    __table_args__ = (Index("ix_favourites_property", "property_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    property_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[CreatedAt]


class SavedSearch(Base):
    """Stored filters, in the same form as the search address."""

    __tablename__ = "saved_searches"
    __table_args__ = (UniqueConstraint("user_id", "name"),)

    id: Mapped[UuidKey]
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str]
    filters: Mapped[dict[str, Any]]
    alert_frequency: Mapped[str] = mapped_column(server_default=text("'none'"))
    last_alert_at: Mapped[datetime | None]
    created_at: Mapped[CreatedAt]
