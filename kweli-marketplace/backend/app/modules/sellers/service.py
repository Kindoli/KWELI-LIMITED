"""Rules for sellers."""

import secrets
import uuid
from datetime import timedelta

from sqlalchemy import Row
from sqlalchemy.orm import Session

from app.core import rate_limit
from app.core.errors import FieldError, NotFoundError
from app.core.text import slugify
from app.modules.geography import lookup
from app.modules.identity.service import CurrentUser, add_role, require_verified_contacts
from app.modules.sellers import repository
from app.modules.sellers.models import SellerMember, SellerProfile
from app.modules.sellers.schemas import BUSINESSES, RegisterSellerBody, SellerPrivate, SellerPublic
from app.modules.verification.service import seller_is_verified


def list_memberships(session: Session, user_id: uuid.UUID) -> list[Row[uuid.UUID, str, str]]:
    """The active sellers a person may act for: id, name and permission."""
    return repository.memberships(session, user_id)


def register(session: Session, current: CurrentUser, body: RegisterSellerBody) -> SellerPrivate:
    require_verified_contacts(current.user)
    if body.category in BUSINESSES and not body.registration_number:
        raise FieldError("registration_number", "A business needs its registration number.")
    if not lookup.country_is_active(session, body.country_code):
        raise FieldError("country_code", "KWELI is not open in this country yet.")
    rate_limit.limit("seller-register", str(current.user.id), 5, timedelta(days=1))

    seller = SellerProfile(**body.model_dump(), slug=_free_slug(session, body.display_name))
    session.add(seller)
    session.flush()
    session.add(SellerMember(seller_id=seller.id, user_id=current.user.id, permission="owner"))
    add_role(session, current.user.id, "seller")
    session.flush()
    return get_private(session, current.user.id, seller.id)


def _free_slug(session: Session, name: str) -> str:
    """The name in the page address. A few random letters are added if another seller has it."""
    slug = slugify(name) or "seller"
    return f"{slug}-{secrets.token_hex(3)}" if repository.slug_is_taken(session, slug) else slug


def get_private(session: Session, user_id: uuid.UUID, seller_id: uuid.UUID) -> SellerPrivate:
    seller = session.get(SellerProfile, seller_id)
    member = session.get(SellerMember, (seller_id, user_id))
    if seller is None or member is None:
        raise NotFoundError
    return SellerPrivate.model_validate(
        {
            **{name: getattr(seller, name) for name in SellerPrivate.model_fields if hasattr(seller, name)},
            "seller_verified": seller_is_verified(session, seller_id),
            "my_permission": member.permission,
        }
    )


def get_public(session: Session, seller_id: uuid.UUID) -> SellerPublic:
    return SellerPublic.model_validate(session.get_one(SellerProfile, seller_id), from_attributes=True)
