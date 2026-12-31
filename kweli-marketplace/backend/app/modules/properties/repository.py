"""Database queries for listings and their fixed lists."""

import uuid
from collections.abc import Collection, Sequence
from datetime import datetime

from sqlalchemy import Row, delete, func, or_, select, update
from sqlalchemy.orm import Session

from app.modules.properties.models import (
    Amenity,
    Property,
    PropertyAmenity,
    PropertyCategory,
    PropertyDocument,
    PropertyFeature,
    PropertyImage,
    PropertyLocation,
    PropertyStatusHistory,
)


def count_published_by_kind(session: Session, location_id: int) -> dict[str, int]:
    statement = (
        select(PropertyCategory.kind, func.count())
        .join(Property, Property.category_code == PropertyCategory.code)
        .join(PropertyLocation, PropertyLocation.property_id == Property.id)
        .where(Property.status == "published", PropertyLocation.location_id == location_id)
        .group_by(PropertyCategory.kind)
    )
    return {kind: count for kind, count in session.execute(statement)}


def count_published_by_place(session: Session) -> dict[int, int]:
    statement = (
        select(PropertyLocation.location_id, func.count())
        .join(Property, Property.id == PropertyLocation.property_id)
        .where(Property.status == "published", PropertyLocation.location_id.is_not(None))
        .group_by(PropertyLocation.location_id)
    )
    return {place: count for place, count in session.execute(statement) if place is not None}


def list_categories(session: Session) -> Sequence[PropertyCategory]:
    """The categories a listing can have. "Land" and "Homes" only group the others, so they are left out."""
    statement = (
        select(PropertyCategory)
        .where(PropertyCategory.is_active, PropertyCategory.parent_code.is_not(None))
        .order_by(PropertyCategory.kind.desc(), PropertyCategory.sort_order)
    )
    return session.scalars(statement).all()


def list_amenities(session: Session) -> Sequence[Amenity]:
    return session.scalars(select(Amenity).order_by(Amenity.name)).all()


# ---------- One listing ----------


def get(session: Session, property_id: uuid.UUID, *, lock: bool = False) -> Property | None:
    """With lock, a second change to the same listing waits until this one is finished."""
    return session.get(Property, property_id, with_for_update=lock, populate_existing=lock)


def get_by_slug(session: Session, slug: str) -> Property | None:
    return session.scalars(select(Property).where(Property.slug == slug)).one_or_none()


def category_of(session: Session, listing: Property) -> PropertyCategory:
    return session.get_one(PropertyCategory, listing.category_code)


def images_of(session: Session, property_id: uuid.UUID) -> Sequence[PropertyImage]:
    return session.scalars(
        select(PropertyImage)
        .where(PropertyImage.property_id == property_id)
        .order_by(PropertyImage.sort_order, PropertyImage.created_at)
    ).all()


def clear_cover(session: Session, property_id: uuid.UUID) -> None:
    """The database allows one cover, so the old one goes before a new one is chosen."""
    session.execute(
        update(PropertyImage).where(PropertyImage.property_id == property_id).values(is_cover=False)
    )


def documents_of(session: Session, property_id: uuid.UUID) -> Sequence[PropertyDocument]:
    return session.scalars(
        select(PropertyDocument)
        .where(PropertyDocument.property_id == property_id)
        .order_by(PropertyDocument.created_at)
    ).all()


def amenities_of(session: Session, property_id: uuid.UUID) -> Sequence[Amenity]:
    return session.scalars(
        select(Amenity)
        .join(PropertyAmenity, PropertyAmenity.amenity_code == Amenity.code)
        .where(PropertyAmenity.property_id == property_id)
        .order_by(Amenity.name)
    ).all()


def replace_amenities(session: Session, property_id: uuid.UUID, codes: Collection[str]) -> None:
    session.execute(delete(PropertyAmenity).where(PropertyAmenity.property_id == property_id))
    session.add_all(PropertyAmenity(property_id=property_id, amenity_code=code) for code in codes)


def features_of(session: Session, property_id: uuid.UUID) -> Sequence[PropertyFeature]:
    return session.scalars(
        select(PropertyFeature)
        .where(PropertyFeature.property_id == property_id)
        .order_by(PropertyFeature.sort_order)
    ).all()


def replace_features(session: Session, property_id: uuid.UUID, features: Sequence[tuple[str, str]]) -> None:
    session.execute(delete(PropertyFeature).where(PropertyFeature.property_id == property_id))
    session.add_all(
        PropertyFeature(property_id=property_id, label=label, value=value, sort_order=order)
        for order, (label, value) in enumerate(features)
    )


def history_of(session: Session, property_id: uuid.UUID) -> Sequence[PropertyStatusHistory]:
    return session.scalars(
        select(PropertyStatusHistory)
        .where(PropertyStatusHistory.property_id == property_id)
        .order_by(PropertyStatusHistory.id)
    ).all()


def last_change_to(session: Session, property_id: uuid.UUID, status: str) -> datetime | None:
    return session.scalar(
        select(func.max(PropertyStatusHistory.changed_at)).where(
            PropertyStatusHistory.property_id == property_id, PropertyStatusHistory.to_status == status
        )
    )


# ---------- A seller's list ----------


def list_mine(
    session: Session,
    all_of: Collection[uuid.UUID],
    assigned_in: Collection[uuid.UUID],
    user_id: uuid.UUID,
    status: str | None,
    *,
    offset: int,
    limit: int,
) -> tuple[Sequence[Row[Property, str, str | None]], int]:
    """Owners and managers see every listing of their seller. Agents see those assigned to them."""
    allowed = or_(
        Property.seller_id.in_(all_of),
        Property.seller_id.in_(assigned_in) & (Property.assigned_user_id == user_id),
    )
    if status:
        allowed &= Property.status == status
    rows = (
        select(Property, PropertyCategory.kind, PropertyImage.blob_key)
        .join(PropertyCategory, PropertyCategory.code == Property.category_code)
        .outerjoin(PropertyImage, (PropertyImage.property_id == Property.id) & PropertyImage.is_cover)
        .where(allowed)
        .order_by(Property.updated_at.desc(), Property.id)
        .offset(offset)
        .limit(limit)
    )
    total = session.scalar(select(func.count()).select_from(Property).where(allowed))
    return session.execute(rows).all(), total or 0
