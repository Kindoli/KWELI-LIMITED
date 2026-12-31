"""Database queries for sellers."""

import uuid

from sqlalchemy import Row, exists, select
from sqlalchemy.orm import Session

from app.modules.sellers.models import SellerMember, SellerProfile


def memberships(session: Session, user_id: uuid.UUID) -> list[Row[uuid.UUID, str, str]]:
    statement = (
        select(SellerProfile.id, SellerProfile.display_name, SellerMember.permission)
        .join(SellerMember, SellerMember.seller_id == SellerProfile.id)
        .where(SellerMember.user_id == user_id, SellerProfile.status == "active")
        .order_by(SellerProfile.display_name)
    )
    return list(session.execute(statement).all())


def slug_is_taken(session: Session, slug: str) -> bool:
    return bool(session.scalar(select(exists().where(SellerProfile.slug == slug))))
