"""What the account endpoints accept and return."""

import re
import uuid
from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    StringConstraints,
    model_validator,
)
from pydantic_core import PydanticCustomError

from app.core.text import plain_text

Role = Literal["buyer", "seller", "partner", "reviewer", "finance", "admin"]


def _phone(value: object) -> object:
    """People type spaces and dashes. Remove them, then insist on the international form."""
    if isinstance(value, str):
        value = value.translate(str.maketrans("", "", " -()"))
        if not re.fullmatch(r"\+[1-9][0-9]{7,14}", value):
            raise PydanticCustomError("phone", "Start with + and the country code, as in +256 700 000000.")
    return value


FullName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=2, max_length=120),
    AfterValidator(plain_text),
]
Phone = Annotated[str, BeforeValidator(_phone)]
Country = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]
Code = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]{6}$")]
LinkToken = Annotated[str, StringConstraints(min_length=20, max_length=100)]
Secret = Annotated[SecretStr, Field(min_length=1, max_length=1000)]  # exact rules are in passwords.py


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RegisterBody(Body):
    email: EmailStr
    password: Secret
    full_name: FullName
    country_code: Country | None = None
    accept_terms_version: str
    accept_privacy_version: str
    marketing: bool = False
    wants_to_sell: bool = False


class LoginBody(Body):
    email: EmailStr
    password: Secret


class EmailBody(Body):
    email: EmailStr


class ResetPasswordBody(Body):
    token: LinkToken
    new_password: Secret


class TokenBody(Body):
    token: LinkToken


class PhoneBody(Body):
    phone: Phone


class CodeBody(Body):
    code: Code


class ChangePasswordBody(Body):
    current_password: Secret
    new_password: Secret


class ProfileBody(Body):
    full_name: FullName | None = None
    phone: Phone | None = None
    country_code: Country | None = None

    @model_validator(mode="after")
    def keep_the_name(self) -> Self:
        if "full_name" in self.model_fields_set and self.full_name is None:
            raise ValueError("Your name cannot be empty.")
        return self


class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    phone: str | None
    country_code: str | None
    roles: list[Role]
    email_verified: bool
    phone_verified: bool
    mfa_enabled: bool
    wants_to_sell: bool
    status: Literal["active", "suspended", "deleted"]


class LoginResult(BaseModel):
    user: UserOut
    mfa_required: bool


class Membership(BaseModel):
    id: uuid.UUID
    display_name: str
    permission: Literal["owner", "manager", "agent"]


class Me(BaseModel):
    user: UserOut
    sellers: list[Membership]


class SessionExpiry(BaseModel):
    expires_at: datetime


class MfaSetup(BaseModel):
    secret: str
    otpauth_uri: str


class MfaResult(BaseModel):
    mfa_passed: bool
