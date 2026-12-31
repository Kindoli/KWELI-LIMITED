"""What the public sees about checks."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

CheckType = Literal["document_review", "inspection", "kweli_verified"]


class Badges(BaseModel):
    seller_verified: bool = False
    documents_reviewed: bool = False
    independently_inspected: bool = False
    kweli_verified: bool = False


class PublicCheck(BaseModel):
    """Never add names of people or internal notes here."""

    type: CheckType
    summary: str | None
    performed_by_kind: str
    performed_on: date
    valid_until: date
    limitations: str | None
