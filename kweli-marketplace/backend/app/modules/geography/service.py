"""Rules for places."""

from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.modules.geography import repository
from app.modules.geography.schemas import (
    DistrictItem,
    LocationDetail,
    LocationItem,
    LocationPage,
    LocationQuery,
)
from app.modules.properties import service as properties


def list_locations(session: Session, query: LocationQuery) -> list[LocationItem]:
    counts = properties.count_by_place(session)
    return [
        LocationItem(
            id=place.id,
            name=place.name,
            slug=place.slug,
            district=district,
            is_popular=place.is_popular,
            listing_count=counts.get(place.id, 0),
        )
        for place, district in repository.find_locations(session, query)
    ]


def list_districts(session: Session) -> list[DistrictItem]:
    return [DistrictItem(name=row.name, slug=row.slug) for row in repository.list_districts(session)]


def get_location_page(session: Session, slug: str) -> LocationPage:
    row = repository.get_location(session, slug)
    if row is None:
        raise NotFoundError
    place, district = row
    listing_count, kinds = properties.summarise_location(session, place.id)
    return LocationPage(
        location=LocationDetail(
            name=place.name, slug=place.slug, district=district, intro_text=place.intro_text
        ),
        listing_count=listing_count,
        typical_kinds=kinds,
    )
