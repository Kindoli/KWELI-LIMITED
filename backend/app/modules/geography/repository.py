"""Database queries for places. Only places in active countries are ever returned."""

from collections.abc import Sequence

from sqlalchemy import Row, Select, select
from sqlalchemy.orm import Session

from app.modules.geography.models import Country, District, Location, Region
from app.modules.geography.schemas import LocationQuery


def _active_locations() -> Select[Location, str]:
    return (
        select(Location, District.name)
        .join(District, District.id == Location.district_id)
        .join(Region, Region.id == District.region_id)
        .join(Country, Country.code == Region.country_code)
        .where(Country.is_active)
    )


def find_locations(session: Session, query: LocationQuery) -> list[Row[Location, str]]:
    statement = _active_locations().order_by(Location.is_popular.desc(), Location.name)
    if query.country:
        statement = statement.where(Country.code == query.country)
    if query.district:
        statement = statement.where(District.slug == query.district)
    if query.q:
        # autoescape treats % and _ as ordinary characters
        statement = statement.where(Location.name.icontains(query.q, autoescape=True))
    if query.popular is not None:
        statement = statement.where(Location.is_popular == query.popular)
    return list(session.execute(statement).all())


def get_location(session: Session, slug: str) -> Row[Location, str] | None:
    return session.execute(_active_locations().where(Location.slug == slug)).one_or_none()


def list_districts(session: Session) -> Sequence[District]:
    return session.scalars(_active_districts().order_by(District.name)).all()


def get_district(session: Session, slug: str) -> District | None:
    return session.scalars(_active_districts().where(District.slug == slug)).one_or_none()


def _active_districts() -> Select[District]:
    return (
        select(District)
        .join(Region, Region.id == District.region_id)
        .join(Country, Country.code == Region.country_code)
        .where(Country.is_active)
    )


def slugs_of(session: Session, district_id: int, location_id: int | None) -> tuple[str, str | None]:
    district = session.scalars(select(District.slug).where(District.id == district_id)).one()
    place = session.scalar(select(Location.slug).where(Location.id == location_id)) if location_id else None
    return district, place


def country_is_active(session: Session, code: str) -> bool:
    return bool(session.scalar(select(Country.is_active).where(Country.code == code)))
