"""What the location endpoints accept and return."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.properties.schemas import Kind

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]{1,80}$")]
Search = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]
CountryCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]


class LocationQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")  # a misspelt filter is an error, not silently ignored

    country: CountryCode | None = None
    district: Slug | None = None
    q: Search | None = None
    popular: bool | None = None


class DistrictItem(BaseModel):
    name: str
    slug: str


class LocationItem(BaseModel):
    id: int
    name: str
    slug: str
    district: str
    is_popular: bool
    listing_count: int


class LocationDetail(BaseModel):
    name: str
    slug: str
    district: str
    intro_text: str | None


class LocationPage(BaseModel):
    location: LocationDetail
    listing_count: int
    typical_kinds: list[Kind]
