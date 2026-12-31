"""What the listing endpoints accept and return, and the fixed choices for a listing."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PlainSerializer,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.core.text import clean_paragraphs, plain_text
from app.modules.sellers.schemas import SellerCategory
from app.modules.verification.schemas import Badges, PublicCheck

# These match the CHECK rules in the database. A test compares them.
Kind = Literal["land", "home"]
Tenure = Literal["mailo", "freehold", "leasehold", "customary"]
LandUnit = Literal["acre", "decimal", "sqm", "hectare"]
Condition = Literal["new", "excellent", "good", "needs_work", "under_construction"]
Status = Literal[
    "draft",
    "submitted",
    "changes_requested",
    "published",
    "paused",
    "under_offer",
    "sold",
    "withdrawn",
    "expired",
    "rejected",
]
DocumentType = Literal[
    "certificate_of_title",
    "registry_search",
    "survey_plan",
    "sale_agreement",
    "lease",
    "building_permit",
    "valuation",
    "family_consent",
    "authority_to_sell",
    "other",
]
ScanStatus = Literal["pending", "clean", "infected", "failed"]

# Numbers travel as text, so no digits are lost: 180000000.00 is sent as "180000000"
Number = Annotated[Decimal, PlainSerializer(lambda value: f"{value.normalize():f}", return_type=str)]
Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]{1,80}$")]


# ---------- Fixed lists ----------


class CategoryItem(BaseModel):
    code: str
    name: str
    kind: Kind


class AmenityItem(BaseModel):
    code: str
    name: str
    applies_to: Literal["land", "home", "both"]


class Limits(BaseModel):
    min_images: int
    max_images: int


class DocumentVersions(BaseModel):
    terms: str
    privacy: str


class Reference(BaseModel):
    categories: list[CategoryItem]
    amenities: list[AmenityItem]
    tenures: list[Tenure]
    units: list[LandUnit]
    limits: Limits
    document_versions: DocumentVersions


# ---------- What sellers send ----------


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=5, max_length=120), AfterValidator(plain_text)
]
Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120), AfterValidator(plain_text)
]
Notes = Annotated[str, AfterValidator(clean_paragraphs), StringConstraints(min_length=1, max_length=1000)]
Description = Annotated[
    str, AfterValidator(clean_paragraphs), StringConstraints(min_length=1, max_length=6000)
]
Money = Annotated[Decimal, Field(gt=0, lt=Decimal(10) ** 16, decimal_places=2)]
Size = Annotated[Decimal, Field(gt=0, lt=Decimal(10) ** 7, decimal_places=3)]
Rooms = Annotated[int, Field(ge=0, le=50)]


class NewListingBody(Body):
    seller_id: uuid.UUID
    category_code: str = Field(max_length=60)
    title: Title | None = None


class LocationBody(Body):
    district: Slug
    place: Slug | None = None
    address: Notes | None = None
    latitude: Annotated[Decimal, Field(decimal_places=8)] | None = None
    longitude: Annotated[Decimal, Field(decimal_places=8)] | None = None
    show_exact: bool = False

    @model_validator(mode="after")
    def check_position(self) -> Self:
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Give both numbers of the map position.")
        # Uganda with a small margin. It also catches the two numbers in the wrong order.
        if self.latitude is not None and self.longitude is not None:
            if not (Decimal("-1.6") <= self.latitude <= Decimal("4.4")) or not (
                Decimal("29.4") <= self.longitude <= Decimal("35.2")
            ):
                raise ValueError("This position is outside Uganda. Latitude comes first, then longitude.")
            step = Decimal("0.000001")
            self.latitude, self.longitude = self.latitude.quantize(step), self.longitude.quantize(step)
        return self


class Feature(Body):
    label: Annotated[Line, Field(max_length=60)]
    value: Line


class ListingBody(Body):
    """Every field is optional, so each step of the form can be saved alone. null empties a field."""

    title: Title | None = None
    description: Description | None = None
    category_code: str | None = Field(None, max_length=60)
    price: Money | None = None
    currency: Literal["UGX", "USD"] = "UGX"
    is_negotiable: bool = False
    tenure: Tenure | None = None
    lease_years_remaining: Annotated[int, Field(ge=1, le=999)] | None = None
    land_size: Size | None = None
    land_size_unit: LandUnit | None = None
    bedrooms: Rooms | None = None
    bathrooms: Rooms | None = None
    floor_area_sqm: Annotated[Decimal, Field(gt=0, lt=Decimal(10) ** 7, decimal_places=2)] | None = None
    year_built: Annotated[int, Field(ge=1850, le=2100)] | None = None
    condition: Condition | None = None
    has_title: bool | None = None
    title_reference: Line | None = None
    no_title_reason: Notes | None = None
    has_encumbrances: bool | None = None
    encumbrance_details: Notes | None = None
    has_occupants: bool | None = None
    occupant_details: Notes | None = None
    location: LocationBody | None = None
    amenities: list[str] = Field(default=[], max_length=50)
    features: list[Feature] = Field(default=[], max_length=20)
    confirm_material_change: bool = False

    @field_validator("features")
    @classmethod
    def different_labels(cls, features: list[Feature]) -> list[Feature]:
        if len({feature.label for feature in features}) < len(features):
            raise ValueError("Use each name once.")
        return features

    @model_validator(mode="after")
    def size_and_unit_together(self) -> Self:
        if ("land_size" in self.model_fields_set) != ("land_size_unit" in self.model_fields_set):
            raise ValueError("Send land_size and land_size_unit together.")
        if self.land_size is not None and self.land_size_unit is None:
            raise ValueError("Choose a unit for the size.")
        return self


class SubmitBody(Body):
    declaration_accepted: Literal[True]


class StatusBody(Body):
    status: Literal["published", "paused", "under_offer", "sold", "withdrawn", "draft"]
    reason: Annotated[str, AfterValidator(clean_paragraphs), StringConstraints(max_length=500)] | None = None


class NewImageBody(Body):
    upload_key: str = Field(max_length=200)
    alt_text: Line | None = None


class ImageChange(Body):
    id: uuid.UUID
    sort_order: Annotated[int, Field(ge=0, le=100)]
    alt_text: Line | None = None
    is_cover: bool


class ImagesBody(Body):
    images: list[ImageChange] = Field(min_length=1, max_length=100)

    @field_validator("images")
    @classmethod
    def one_cover(cls, images: list[ImageChange]) -> list[ImageChange]:
        if sum(image.is_cover for image in images) != 1:
            raise ValueError("Choose exactly one cover photograph.")
        return images


class NewDocumentBody(Body):
    upload_key: str = Field(max_length=200)
    document_type: DocumentType
    filename: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


# ---------- What the API returns ----------


class ImageOut(BaseModel):
    id: uuid.UUID
    url_400: str
    url_800: str
    url_1600: str
    alt_text: str | None
    width: int
    height: int
    sort_order: int
    is_cover: bool


class DocumentOut(BaseModel):
    """Contains no address for the file, because documents are private."""

    id: uuid.UUID
    document_type: DocumentType
    original_filename: str
    content_type: str
    size_bytes: int
    scan_status: ScanStatus
    created_at: datetime


class FeatureOut(BaseModel):
    label: str
    value: str


class ListingItem(BaseModel):
    """One row in a seller's own list. A draft may have gaps."""

    id: uuid.UUID
    reference: str
    slug: str | None
    title: str | None
    kind: Kind
    category: str
    status: Status
    price: Number | None
    currency: str
    location_label: str | None
    cover_image_url: str | None
    badges: Badges
    updated_at: datetime
    expires_at: datetime | None


class Page[Item](BaseModel):
    items: list[Item]
    page: int
    page_size: int
    total: int


class PublicMap(BaseModel):
    latitude: Number
    longitude: Number
    is_exact: bool


class PublicSeller(BaseModel):
    slug: str
    display_name: str
    category: SellerCategory
    seller_verified: bool


class PropertyDetail(BaseModel):
    """Public. Every field here is on purpose. Never add an address, a title reference, exact coordinates,
    or the details typed about encumbrances and occupants.
    """

    id: uuid.UUID
    reference: str
    slug: str
    title: str
    kind: Kind
    category: str
    category_name: str
    status: Status
    price: Number
    currency: str
    is_negotiable: bool
    location_label: str | None
    description: str
    land_size_sqm: Number | None
    land_size_unit: LandUnit | None
    bedrooms: int | None
    bathrooms: int | None
    floor_area_sqm: Number | None
    year_built: int | None
    condition: Condition | None
    tenure: Tenure
    lease_years_remaining: int | None
    has_title: bool
    encumbrances_declared: bool
    occupants_declared: bool
    amenities: list[AmenityItem]
    features: list[FeatureOut]
    images: list[ImageOut]
    map: PublicMap | None
    seller: PublicSeller
    badges: Badges
    checks: list[PublicCheck]
    is_featured: bool
    published_at: datetime


class PrivateLocation(BaseModel):
    district: str
    place: str | None
    address: str | None
    latitude: Number | None
    longitude: Number | None
    show_exact: bool


class StatusChange(BaseModel):
    from_status: Status | None
    to_status: Status
    reason: str | None
    changed_at: datetime


class MissingItem(BaseModel):
    code: str
    message: str


class PropertyPrivate(BaseModel):
    """For the seller's own team."""

    id: uuid.UUID
    reference: str
    slug: str | None
    seller_id: uuid.UUID
    status: Status
    kind: Kind
    category_code: str
    title: str | None
    description: str | None
    price: Number | None
    currency: str
    is_negotiable: bool
    tenure: Tenure | None
    lease_years_remaining: int | None
    land_size: Number | None
    land_size_unit: LandUnit | None
    bedrooms: int | None
    bathrooms: int | None
    floor_area_sqm: Number | None
    year_built: int | None
    condition: Condition | None
    has_title: bool | None
    title_reference: str | None
    no_title_reason: str | None
    has_encumbrances: bool | None
    encumbrance_details: str | None
    has_occupants: bool | None
    occupant_details: str | None
    location: PrivateLocation | None
    amenities: list[str]
    features: list[FeatureOut]
    images: list[ImageOut]
    documents: list[DocumentOut]
    badges: Badges
    missing_items: list[MissingItem]
    staff_hold: bool
    expires_at: datetime | None
    updated_at: datetime
    status_history: list[StatusChange]
