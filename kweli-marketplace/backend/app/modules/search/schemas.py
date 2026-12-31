"""What the search endpoints accept and return."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.modules.geography.schemas import Search, Slug
from app.modules.properties.schemas import Kind, LandUnit, Page, Status, Tenure
from app.modules.verification.schemas import Badges

Code = Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]{1,60}$")]
Codes = Annotated[list[Code], Field(max_length=30)]
Slugs = Annotated[list[Slug], Field(max_length=30)]
Money = Annotated[Decimal, Field(ge=0, lt=Decimal(10) ** 16, decimal_places=2)]
Size = Annotated[Decimal, Field(ge=0, lt=Decimal(10) ** 12, decimal_places=2)]
Rooms = Annotated[int, Field(ge=0, le=50)]
Sort = Literal["relevance", "newest", "price_asc", "price_desc", "size_asc", "size_desc"]
Check = Literal["seller_verified", "documents_reviewed", "independently_inspected", "kweli_verified"]


class SearchQuery(BaseModel):
    """The filters in the address. Choices in one list widen a search, except checks and amenities."""

    model_config = ConfigDict(extra="forbid")  # a misspelt filter is an error, not silently ignored

    q: Search | None = None
    kind: Kind | None = None
    category: Codes = []
    district: Slugs = []
    location: Slugs = []
    price_min: Money | None = None
    price_max: Money | None = None
    currency: Literal["UGX", "USD"] = "UGX"
    land_min_sqm: Size | None = None
    land_max_sqm: Size | None = None
    bedrooms_min: Rooms | None = None
    bathrooms_min: Rooms | None = None
    tenure: Annotated[list[Tenure], Field(max_length=4)] = []
    status: Annotated[list[Check], Field(max_length=4)] = []
    amenities: Codes = []
    is_luxury: bool | None = None
    sort: Sort | None = None
    page: Annotated[int, Field(ge=1, le=50)] = 1
    page_size: Annotated[int, Field(ge=1, le=60)] = 24

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        for low, high in ((self.price_min, self.price_max), (self.land_min_sqm, self.land_max_sqm)):
            if low is not None and high is not None and low > high:
                raise ValueError("The lowest value is above the highest.")
        if self.sort == "relevance" and self.q is None:
            raise ValueError("Sorting by relevance needs words to search for.")
        return self


class PropertyCard(BaseModel):
    id: uuid.UUID
    reference: str
    slug: str
    title: str
    kind: Kind
    category: str
    price: Decimal
    currency: str
    location_label: str | None
    land_size_sqm: Decimal | None
    land_size_unit: LandUnit | None
    bedrooms: int | None
    bathrooms: int | None
    tenure: Tenure
    cover_image_url: str | None
    badges: Badges
    is_featured: bool
    status: Status
    published_at: datetime


class SearchPage(Page[PropertyCard]):
    featured: list[PropertyCard]


class SitemapProperty(BaseModel):
    slug: str
    changed_at: datetime


class Sitemap(BaseModel):
    properties: list[SitemapProperty]
    places: list[str]
