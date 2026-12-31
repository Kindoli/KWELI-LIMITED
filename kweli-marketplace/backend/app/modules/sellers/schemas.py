"""What the seller endpoints accept and return."""

import uuid
from datetime import date
from typing import Annotated, Literal, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, StringConstraints, model_validator

from app.core.text import plain_text
from app.modules.identity.schemas import Phone

SellerCategory = Literal["individual_owner", "landowner", "agent", "agency", "developer"]
Permission = Literal["owner", "manager", "agent"]
BUSINESSES = ("agency", "developer")

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120), AfterValidator(plain_text)
]
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60), AfterValidator(plain_text)
]
Bio = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)]


class RegisterSellerBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: SellerCategory
    display_name: Name
    legal_name: Name
    contact_email: EmailStr
    contact_phone: Phone
    country_code: Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")] = "UG"
    bio: Bio | None = None
    registration_number: ShortText | None = None
    tax_identifier: ShortText | None = None
    licence_number: ShortText | None = None
    licence_authority: ShortText | None = None
    licence_expires_on: date | None = None

    @model_validator(mode="after")
    def drop_empty_bio(self) -> Self:
        self.bio = self.bio or None
        return self


class SellerPublic(BaseModel):
    """Never add a legal name, contact detail, licence or tax number here."""

    id: uuid.UUID
    slug: str
    display_name: str
    category: SellerCategory
    bio: str | None


class SellerPrivate(SellerPublic):
    legal_name: str
    registration_number: str | None
    tax_identifier: str | None
    licence_number: str | None
    licence_authority: str | None
    licence_expires_on: date | None
    country_code: str
    contact_email: str
    contact_phone: str
    status: Literal["active", "suspended", "closed"]
    seller_verified: bool
    my_permission: Permission
