"""Search queries. This module only reads, so it may join the tables of other modules in one query."""

import uuid
from collections.abc import Collection, Sequence
from decimal import Decimal
from functools import reduce
from typing import Any

from sqlalchemy import ColumnElement, Row, Select, and_, func, literal_column, select
from sqlalchemy.orm import Session

from app.modules.geography.models import District, Location
from app.modules.properties.models import (
    Property,
    PropertyAmenity,
    PropertyCategory,
    PropertyImage,
    PropertyLocation,
)
from app.modules.search.schemas import SearchQuery
from app.modules.verification.repository import badges_view

IS_PUBLISHED = Property.status == "published"
Card = Row[Property, str, str | None]


def words_query(words: Collection[str]) -> ColumnElement[bool]:
    """Every word must appear. Titles hold word stems and place names whole words, so either may match."""
    english: ColumnElement[Any] = literal_column("'english'::regconfig")
    simple: ColumnElement[Any] = literal_column("'simple'::regconfig")
    each: list[ColumnElement[bool]] = [
        func.plainto_tsquery(english, word).op("||")(func.plainto_tsquery(simple, word)).self_group()
        for word in words
    ]
    return reduce(lambda left, right: left.op("&&")(right), each)


def matching(query: SearchQuery, words: Collection[str], kinds: Collection[str]) -> list[ColumnElement[bool]]:
    """The filters as conditions, all of which must hold."""
    conditions: list[ColumnElement[bool]] = [IS_PUBLISHED]
    if words:
        conditions.append(Property.search_vector.op("@@")(words_query(words)))
    if kinds or query.category:
        categories = select(PropertyCategory.code)
        if kinds:
            categories = categories.where(PropertyCategory.kind.in_(kinds))
        if query.category:
            categories = categories.where(PropertyCategory.code.in_(query.category))
        conditions.append(Property.category_code.in_(categories))
    if query.district:
        districts = select(PropertyLocation.property_id).join(
            District, District.id == PropertyLocation.district_id
        )
        conditions.append(Property.id.in_(districts.where(District.slug.in_(query.district))))
    if query.location:
        places = select(PropertyLocation.property_id).join(
            Location, Location.id == PropertyLocation.location_id
        )
        conditions.append(Property.id.in_(places.where(Location.slug.in_(query.location))))
    if query.price_min is not None or query.price_max is not None:
        conditions.append(Property.currency == query.currency)

    lowest = {
        Property.price: query.price_min,
        Property.land_size_sqm: query.land_min_sqm,
        Property.bedrooms: query.bedrooms_min,
        Property.bathrooms: query.bathrooms_min,
    }
    highest = {Property.price: query.price_max, Property.land_size_sqm: query.land_max_sqm}
    conditions += [column >= value for column, value in lowest.items() if value is not None]
    conditions += [column <= value for column, value in highest.items() if value is not None]

    if query.tenure:
        conditions.append(Property.tenure.in_(query.tenure))
    if query.is_luxury is not None:
        conditions.append(Property.is_luxury == query.is_luxury)
    if query.status:
        checked = select(badges_view.c.property_id).where(*(badges_view.c[name] for name in query.status))
        conditions.append(Property.id.in_(checked))
    conditions += [
        Property.id.in_(select(PropertyAmenity.property_id).where(PropertyAmenity.amenity_code == code))
        for code in set(query.amenities)
    ]
    return conditions


def order(query: SearchQuery, words: Collection[str]) -> list[Any]:
    """Ends with the id, so nothing repeats or disappears between pages."""
    newest: list[Any] = [Property.published_at.desc(), Property.id]
    match query.sort or ("relevance" if words else "newest"):
        case "relevance" if words:
            rank = func.ts_rank(Property.search_vector, words_query(words))
            return [rank.desc(), *newest]
        case "price_asc" | "price_desc" as sort:
            # Shillings and dollars cannot be compared, so the chosen currency comes first
            price = Property.price.asc() if sort == "price_asc" else Property.price.desc()
            return [(Property.currency == query.currency).desc(), Property.currency, price, *newest]
        case "size_asc":
            return [Property.land_size_sqm.asc().nulls_last(), *newest]
        case "size_desc":
            return [Property.land_size_sqm.desc().nulls_last(), *newest]
        case _:
            return [*newest]


def cards() -> Select[Property, str, str | None]:
    return (
        select(Property, PropertyCategory.kind, PropertyImage.blob_key)
        .join(PropertyCategory, PropertyCategory.code == Property.category_code)
        .outerjoin(PropertyImage, and_(PropertyImage.property_id == Property.id, PropertyImage.is_cover))
    )


def find(
    session: Session,
    conditions: Collection[ColumnElement[bool]],
    ordering: Collection[Any],
    *,
    offset: int = 0,
    limit: int,
) -> Sequence[Card]:
    # Choose the few ids first, so that long texts are read only for the listings on this page
    ids = select(Property.id).where(*conditions).order_by(*ordering).offset(offset).limit(limit)
    return session.execute(cards().where(Property.id.in_(ids)).order_by(*ordering)).all()


def count(session: Session, conditions: Collection[ColumnElement[bool]]) -> int:
    return session.scalar(select(func.count()).select_from(Property).where(*conditions)) or 0


def by_reference(session: Session, reference: str) -> Sequence[Card]:
    return session.execute(cards().where(IS_PUBLISHED, Property.reference == reference)).all()


def featured(
    session: Session, ids: Collection[uuid.UUID], conditions: Collection[ColumnElement[bool]], limit: int
) -> Sequence[Card]:
    """In random order, so each seller who paid gets the same chance of being seen."""
    if not ids:
        return []
    return session.execute(
        cards().where(IS_PUBLISHED, Property.id.in_(ids), *conditions).order_by(func.random()).limit(limit)
    ).all()


def similar(
    session: Session, listing: Property, kind: str, lowest: Decimal, highest: Decimal, limit: int
) -> Sequence[Card]:
    district = select(PropertyLocation.district_id).where(PropertyLocation.property_id == listing.id)
    nearby = select(PropertyLocation.property_id).where(
        PropertyLocation.district_id == district.scalar_subquery()
    )
    statement = (
        cards()
        .where(
            IS_PUBLISHED,
            Property.id != listing.id,
            PropertyCategory.kind == kind,
            Property.id.in_(nearby),
            Property.currency == listing.currency,
            Property.price.between(lowest, highest),
        )
        .order_by(func.abs(Property.price - listing.price), Property.id)
        .limit(limit)
    )
    return session.execute(statement).all()


def list_public_addresses(session: Session, limit: int) -> Sequence[Property]:
    return session.scalars(
        select(Property)
        .where(Property.status.in_(("published", "under_offer")), Property.slug.is_not(None))
        .order_by(Property.published_at.desc(), Property.id)
        .limit(limit)
    ).all()


def list_places_with(session: Session, minimum: int) -> Sequence[str]:
    """Places with enough listings for a useful page."""
    return session.scalars(
        select(Location.slug)
        .join(PropertyLocation, PropertyLocation.location_id == Location.id)
        .join(Property, Property.id == PropertyLocation.property_id)
        .where(IS_PUBLISHED)
        .group_by(Location.slug)
        .having(func.count() >= minimum)
        .order_by(Location.slug)
    ).all()
