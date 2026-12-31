"""Database queries for paid promotion."""

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.monetisation.models import FeaturedListing


def list_featured_ids(session: Session) -> Sequence[uuid.UUID]:
    """Promotions running at this moment. The dates decide, even if nobody has closed an old one."""
    return session.scalars(
        select(FeaturedListing.property_id).where(
            FeaturedListing.status == "active",
            FeaturedListing.starts_at <= func.now(),
            FeaturedListing.ends_at > func.now(),
        )
    ).all()
