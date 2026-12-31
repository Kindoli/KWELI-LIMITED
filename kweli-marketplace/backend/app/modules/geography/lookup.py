"""Small questions that other modules ask about places. It imports no other module, so any may use it."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.errors import FieldError
from app.modules.geography import repository


@dataclass(frozen=True)
class Place:
    district_id: int
    location_id: int | None
    label: str


def find_place(session: Session, district_slug: str, location_slug: str | None) -> Place:
    """Turns the choices in a form into a place, and refuses combinations that do not exist."""
    district = repository.get_district(session, district_slug)
    if district is None:
        raise FieldError("location.district", "Choose a district from the list.")
    if location_slug is None:
        return Place(district.id, None, f"{district.name} District")
    row = repository.get_location(session, location_slug)
    if row is None or row[0].district_id != district.id:
        raise FieldError("location.place", "Choose a place in this district.")
    return Place(district.id, row[0].id, f"{row[0].name}, {district.name}")


def slugs_of(session: Session, district_id: int, location_id: int | None) -> tuple[str, str | None]:
    return repository.slugs_of(session, district_id, location_id)


def country_is_active(session: Session, code: str) -> bool:
    return repository.country_is_active(session, code)
