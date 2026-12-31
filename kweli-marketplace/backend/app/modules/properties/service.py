"""Rules for listings: creating, changing, submitting and showing them."""

import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, get_args

from sqlalchemy.orm import Session

from app.core import audit, storage
from app.core.database import act_as
from app.core.errors import AppError, FieldError, NotFoundError
from app.core.security import decrypt, encrypt
from app.core.text import slugify
from app.modules.administration.service import get_platform_settings
from app.modules.geography import lookup
from app.modules.identity.service import CurrentUser, require_verified_contacts
from app.modules.monetisation import service as monetisation
from app.modules.properties import repository, rules
from app.modules.properties.models import Property, PropertyImage, PropertyLocation
from app.modules.properties.schemas import (
    DocumentOut,
    FeatureOut,
    ImageOut,
    Kind,
    LandUnit,
    ListingBody,
    ListingItem,
    LocationBody,
    MissingItem,
    NewListingBody,
    Page,
    PrivateLocation,
    PropertyDetail,
    PropertyPrivate,
    PublicMap,
    PublicSeller,
    Reference,
    StatusBody,
    StatusChange,
    Tenure,
)
from app.modules.sellers import service as sellers
from app.modules.verification import service as verification

MONTH = timedelta(days=30)


def _now() -> datetime:
    return datetime.now(UTC)


# ---------- Fixed lists and totals ----------


def summarise_location(session: Session, location_id: int) -> tuple[int, list[Kind]]:
    """How many published listings a place has, and their kinds with the most common first."""
    counts = repository.count_published_by_kind(session, location_id)
    kinds: list[Kind] = [kind for kind in get_args(Kind) if kind in counts]
    return sum(counts.values()), sorted(kinds, key=lambda kind: -counts[kind])


def count_by_place(session: Session) -> dict[int, int]:
    """Published listings in each place. Places without any are left out."""
    return repository.count_published_by_place(session)


def get_reference(session: Session) -> Reference:
    settings = get_platform_settings(
        session, "min_listing_images", "max_listing_images", "terms_version", "privacy_version"
    )
    return Reference.model_validate(
        {
            "categories": repository.list_categories(session),
            "amenities": repository.list_amenities(session),
            "tenures": get_args(Tenure),
            "units": get_args(LandUnit),
            "limits": {
                "min_images": settings["min_listing_images"],
                "max_images": settings["max_listing_images"],
            },
            "document_versions": {
                "terms": settings["terms_version"],
                "privacy": settings["privacy_version"],
            },
        },
        from_attributes=True,
    )


# ---------- Who may touch a listing ----------


def find_mine(
    session: Session, current: CurrentUser, property_id: uuid.UUID, *, lock: bool = False
) -> Property:
    """The listing, if this person may manage it. Otherwise "not found", which gives nothing away."""
    listing = repository.get(session, property_id, lock=lock)
    if listing is None:
        raise NotFoundError
    permission = _permissions(session, current).get(listing.seller_id)
    if permission is None or (permission == "agent" and listing.assigned_user_id != current.user.id):
        raise NotFoundError
    return listing


def _permissions(session: Session, current: CurrentUser) -> dict[uuid.UUID, str]:
    return {row.id: row.permission for row in sellers.list_memberships(session, current.user.id)}


def require_editable(listing: Property) -> None:
    if listing.status not in rules.EDITABLE:
        raise AppError(
            409,
            "not_editable",
            "This listing is with our reviewers, so it cannot be changed now."
            if listing.status == "submitted"
            else "This listing is closed, so it cannot be changed.",
        )


# ---------- Creating and reading ----------


def create(session: Session, current: CurrentUser, body: NewListingBody) -> PropertyPrivate:
    permission = _permissions(session, current).get(body.seller_id)
    if permission is None:
        raise AppError(403, "forbidden", "Your account does not have access to this.")
    _require_category(session, body.category_code)
    act_as(session, current.user.id)
    listing = Property(
        seller_id=body.seller_id,
        created_by=current.user.id,
        assigned_user_id=current.user.id if permission == "agent" else None,
        category_code=body.category_code,
        title=body.title,
    )
    session.add(listing)
    session.flush()
    session.refresh(listing)
    return describe(session, listing)


def _require_category(session: Session, code: str) -> str:
    for category in repository.list_categories(session):
        if category.code == code:
            return category.kind
    raise FieldError("category_code", "Choose a type from the list.")


def list_mine(session: Session, current: CurrentUser, status: str | None, page: int) -> Page[ListingItem]:
    permissions = _permissions(session, current)
    size = 24
    rows, total = repository.list_mine(
        session,
        [seller for seller, permission in permissions.items() if permission != "agent"],
        [seller for seller, permission in permissions.items() if permission == "agent"],
        current.user.id,
        status,
        offset=(page - 1) * size,
        limit=size,
    )
    badges = verification.badges_of(session, [listing.id for listing, _, _ in rows])
    items = [
        ListingItem.model_validate(
            {
                **columns_of(listing, ListingItem),
                "kind": kind,
                "category": listing.category_code,
                "cover_image_url": image_url(cover, 400) if cover else None,
                "badges": badges[listing.id],
            }
        )
        for listing, kind, cover in rows
    ]
    return Page(items=items, page=page, page_size=size, total=total)


def columns_of(listing: Property, model: type[Any]) -> dict[str, Any]:
    """The columns that have the same name in the table and in the answer."""
    return {name: getattr(listing, name) for name in model.model_fields if hasattr(listing, name)}


def image_url(key: str, width: int) -> str:
    return storage.public_url(f"{key}-{width}.webp")


def describe_image(image: PropertyImage) -> ImageOut:
    urls = {f"url_{width}": image_url(image.blob_key, width) for width in (400, 800, 1600)}
    names = ("id", "alt_text", "width", "height", "sort_order", "is_cover")
    return ImageOut.model_validate({**urls, **{name: getattr(image, name) for name in names}})


def _missing(session: Session, listing: Property, *, with_images: bool) -> dict[str, str]:
    kind = repository.category_of(session, listing).kind
    missing = rules.missing_facts(listing, session.get(PropertyLocation, listing.id), kind)
    if with_images:
        needed = get_platform_settings(session, "min_listing_images")["min_listing_images"]
        short = needed - len(repository.images_of(session, listing.id))
        if short > 0:
            missing["images"] = f"Add {short} more photograph{'' if short == 1 else 's'}."
    return missing


def describe(session: Session, listing: Property) -> PropertyPrivate:
    """Everything, for the seller's own team."""
    session.flush()
    place = session.get(PropertyLocation, listing.id)
    location = None
    if place:
        district, place_slug = lookup.slugs_of(session, place.district_id, place.location_id)
        location = PrivateLocation(
            district=district,
            place=place_slug,
            address=place.address_private,
            latitude=place.latitude,
            longitude=place.longitude,
            show_exact=place.show_exact,
        )
    size = listing.land_size_sqm
    unit = listing.land_size_unit
    reference = listing.title_reference_encrypted
    return PropertyPrivate.model_validate(
        {
            **columns_of(listing, PropertyPrivate),
            "kind": repository.category_of(session, listing).kind,
            "land_size": rules.from_sqm(size, unit) if size is not None and unit else None,
            "title_reference": decrypt(reference) if reference else None,
            "location": location,
            "amenities": [row.code for row in repository.amenities_of(session, listing.id)],
            "features": _features(session, listing),
            "images": [describe_image(row) for row in repository.images_of(session, listing.id)],
            "documents": [
                DocumentOut.model_validate(row, from_attributes=True)
                for row in repository.documents_of(session, listing.id)
            ],
            "badges": verification.badges_of(session, [listing.id])[listing.id],
            "missing_items": [
                MissingItem(code=code, message=message)
                for code, message in _missing(session, listing, with_images=True).items()
            ],
            "status_history": [
                StatusChange.model_validate(row, from_attributes=True)
                for row in repository.history_of(session, listing.id)
            ],
        }
    )


def _features(session: Session, listing: Property) -> list[FeatureOut]:
    return [
        FeatureOut(label=row.label, value=row.value) for row in repository.features_of(session, listing.id)
    ]


# ---------- Changing ----------

DIRECT = (
    "title",
    "description",
    "category_code",
    "price",
    "currency",
    "is_negotiable",
    "tenure",
    "lease_years_remaining",
    "bedrooms",
    "bathrooms",
    "floor_area_sqm",
    "year_built",
    "condition",
    "has_title",
    "no_title_reason",
    "has_encumbrances",
    "encumbrance_details",
    "has_occupants",
    "occupant_details",
)

# Changes to these end the badges, because the checks described something else
ENDS_BADGES = {"location", "size", "tenure", "title"}


def change(
    session: Session, current: CurrentUser, property_id: uuid.UUID, body: ListingBody
) -> PropertyPrivate:
    listing = find_mine(session, current, property_id, lock=True)
    require_editable(listing)
    with session.no_autoflush:  # check first, because the database refuses gaps in anything but a draft
        before = _material_facts(session, listing)
        _apply(session, listing, body)
        if listing.status != "draft" and (missing := _missing(session, listing, with_images=False)):
            raise _incomplete(missing)
    session.flush()

    if listing.status not in rules.UNFINISHED:
        after = _material_facts(session, listing)
        changed = {name for name in before if before[name] != after[name]} - {"price"}
        if _price_is_material(listing, before["price"]):
            changed.add("price")
        if changed:
            _return_to_review(session, current, listing, changed, confirmed=body.confirm_material_change)
    return describe(session, listing)


def _incomplete(missing: dict[str, str]) -> AppError:
    return AppError(422, "listing_incomplete", "Some things are still missing.", fields=missing)


def _material_facts(session: Session, listing: Property) -> dict[str, Any]:
    """The facts that a buyer or reviewer relied on. See PRP-5 in the product requirements."""
    place = session.get(PropertyLocation, listing.id)
    reference = listing.title_reference_encrypted
    return {
        "price": (listing.price, listing.currency),
        "type": listing.category_code,
        "size": listing.land_size_sqm,
        "tenure": (listing.tenure, listing.lease_years_remaining),
        "title": (listing.has_title, decrypt(reference) if reference else None),
        "encumbrances": (listing.has_encumbrances, listing.encumbrance_details),
        "occupants": (listing.has_occupants, listing.occupant_details),
        "location": place
        and (place.district_id, place.location_id, place.address_private, place.latitude, place.longitude),
    }


def _price_is_material(listing: Property, before: tuple[Decimal, str]) -> bool:
    old_price, old_currency = before
    if (listing.price, listing.currency) == before or listing.price is None:
        return False
    approved = listing.reviewed_price or old_price
    listing.reviewed_price = approved
    return listing.currency != old_currency or rules.price_moved_too_far(approved, listing.price)


def _return_to_review(
    session: Session, current: CurrentUser, listing: Property, changed: set[str], *, confirmed: bool
) -> None:
    names = ", ".join(sorted(changed))
    if not confirmed:
        raise AppError(
            409,
            "material_change_confirmation_required",
            f"You changed an important fact ({names}). If you save it, buyers cannot see the listing until "
            "KWELI has reviewed it again.",
        )
    act_as(session, current.user.id, f"Changed after approval: {names}")
    listing.status = "submitted"
    if changed & ENDS_BADGES:
        verification.revoke_property_checks(session, listing.id, f"The seller changed: {names}")


def _apply(session: Session, listing: Property, body: ListingBody) -> None:
    """Copy only the fields that were sent, then empty the ones that no longer make sense."""
    sent = body.model_fields_set
    if "category_code" in sent:
        _require_category(session, body.category_code or "")
    for name in DIRECT:
        if name in sent:
            setattr(listing, name, getattr(body, name))
    if "land_size" in sent:
        size, unit = body.land_size, body.land_size_unit
        listing.land_size_sqm = rules.to_sqm(size, unit) if size is not None and unit else None
        listing.land_size_unit = unit if size is not None else None
    if "title_reference" in sent:
        reference = body.title_reference
        listing.title_reference_encrypted = encrypt(reference) if reference else None
    if "location" in sent and body.location:
        _set_location(session, listing, body.location)

    kind = repository.category_of(session, listing).kind
    if kind == "land":
        for name in ("bedrooms", "bathrooms", "floor_area_sqm", "year_built", "condition"):
            setattr(listing, name, None)
    if listing.tenure != "leasehold":
        listing.lease_years_remaining = None
    if listing.has_title is not True:
        listing.title_reference_encrypted = None
    if listing.has_title is not False:
        listing.no_title_reason = None
    if not listing.has_encumbrances:
        listing.encumbrance_details = None
    if not listing.has_occupants:
        listing.occupant_details = None

    if "amenities" in sent:
        _set_amenities(session, listing, set(body.amenities), kind)
    elif "category_code" in sent:
        suitable = {row.code for row in repository.amenities_of(session, listing.id) if _suits(row, kind)}
        repository.replace_amenities(session, listing.id, suitable)
    if "features" in sent:
        repository.replace_features(session, listing.id, [(row.label, row.value) for row in body.features])


def _suits(amenity: Any, kind: str) -> bool:
    return amenity.applies_to in (kind, "both")


def _set_amenities(session: Session, listing: Property, codes: set[str], kind: str) -> None:
    allowed = {row.code for row in repository.list_amenities(session) if _suits(row, kind)}
    if codes - allowed:
        raise FieldError("amenities", "Choose from the list for this type of property.")
    repository.replace_amenities(session, listing.id, codes)


def _set_location(session: Session, listing: Property, body: LocationBody) -> None:
    found = lookup.find_place(session, body.district, body.place)
    listing.location_label = found.label
    place = session.get(PropertyLocation, listing.id)
    if place is None:
        place = PropertyLocation(property_id=listing.id, show_exact=False)
        session.add(place)
    moved = (place.latitude, place.longitude) != (body.latitude, body.longitude)
    place.district_id, place.location_id = found.district_id, found.location_id
    place.address_private = body.address
    place.latitude, place.longitude = body.latitude, body.longitude

    if body.latitude is None or body.longitude is None:
        place.public_latitude = place.public_longitude = None
    elif body.show_exact:
        place.public_latitude, place.public_longitude = body.latitude, body.longitude
    elif moved or place.show_exact or place.public_latitude is None:
        place.public_latitude, place.public_longitude = rules.blur(body.latitude, body.longitude)
    place.show_exact = body.show_exact


# ---------- Status ----------


def submit(session: Session, current: CurrentUser, property_id: uuid.UUID) -> PropertyPrivate:
    listing = find_mine(session, current, property_id, lock=True)
    if listing.status not in (*rules.UNFINISHED, "expired"):
        raise _wrong_status()
    require_verified_contacts(current.user)
    if missing := _missing(session, listing, with_images=True):
        raise _incomplete(missing)
    if listing.slug is None:
        # The number makes the address unique, and it never changes afterwards, so shared links keep working
        number = listing.reference.removeprefix("KW-P-")
        listing.slug = f"{slugify(listing.title or '') or 'property'}-{number}"
    act_as(session, current.user.id)
    listing.status = "submitted"
    audit.record(
        session,
        "listing_submitted",
        "property",
        listing.id,
        actor_id=current.user.id,
        after={"declaration_accepted": True},
    )
    return describe(session, listing)


def _wrong_status() -> AppError:
    return AppError(409, "invalid_transition", "This is not possible in the listing's present state.")


def change_status(
    session: Session, current: CurrentUser, property_id: uuid.UUID, body: StatusBody
) -> PropertyPrivate:
    listing = find_mine(session, current, property_id, lock=True)
    if body.status not in rules.SELLER_CHANGES.get(listing.status, ()):
        raise _wrong_status()
    if body.status == "withdrawn" and not body.reason:
        raise FieldError("reason", "Please give a reason.")
    if body.status == "published":
        if listing.staff_hold:
            raise AppError(403, "staff_hold", "KWELI paused this listing. Please contact us.")
        _renew_if_expired(session, listing)
    act_as(session, current.user.id, body.reason)
    listing.status = body.status
    return describe(session, listing)


def _renew_if_expired(session: Session, listing: Property) -> None:
    """The seller confirms that the property is still for sale. After 30 days it needs a new review."""
    if listing.expires_at is None or listing.expires_at > _now():
        return
    if listing.expires_at + MONTH < _now():
        raise AppError(
            409,
            "invalid_transition",
            "This listing ended more than 30 days ago. Please submit it for review again.",
        )
    days = get_platform_settings(session, "listing_valid_days")["listing_valid_days"]
    listing.expires_at = _now() + timedelta(days=days)


def delete_draft(session: Session, current: CurrentUser, property_id: uuid.UUID) -> list[str]:
    """Remove a draft. Returns the names of its files, to delete once the change is saved."""
    listing = find_mine(session, current, property_id, lock=True)
    if listing.status != "draft":
        raise AppError(409, "not_a_draft", "Only a draft can be deleted. You can withdraw a listing instead.")
    session.delete(listing)
    return [f"properties/{property_id}/"]


# ---------- The public page ----------


def get_public(session: Session, id_or_slug: str) -> PropertyDetail:
    try:
        listing = _require_public(session, repository.get(session, uuid.UUID(id_or_slug)))
    except ValueError:
        listing = _require_public(session, repository.get_by_slug(session, id_or_slug))

    place = session.get(PropertyLocation, listing.id)
    seller = sellers.get_public(session, listing.seller_id)
    badges = verification.badges_of(session, [listing.id])[listing.id]
    category = repository.category_of(session, listing)
    return PropertyDetail.model_validate(
        {
            **columns_of(listing, PropertyDetail),
            "kind": category.kind,
            "category": category.code,
            "category_name": category.name,
            "encumbrances_declared": listing.has_encumbrances,
            "occupants_declared": listing.has_occupants,
            "amenities": repository.amenities_of(session, listing.id),
            "features": _features(session, listing),
            "images": [describe_image(row) for row in repository.images_of(session, listing.id)],
            "map": PublicMap(
                latitude=place.public_latitude, longitude=place.public_longitude, is_exact=place.show_exact
            )
            if place and place.public_latitude is not None and place.public_longitude is not None
            else None,
            "seller": PublicSeller(
                slug=seller.slug,
                display_name=seller.display_name,
                category=seller.category,
                seller_verified=badges.seller_verified,
            ),
            "badges": badges,
            "checks": verification.list_public_checks(session, listing.id),
            "is_featured": monetisation.is_featured(session, listing.id),
        },
        from_attributes=True,
    )


def find_public(session: Session, property_id: uuid.UUID) -> tuple[Property, str]:
    """A listing that anyone may see, with its kind."""
    listing = _require_public(session, repository.get(session, property_id))
    return listing, repository.category_of(session, listing).kind


def _require_public(session: Session, listing: Property | None) -> Property:
    if listing is None or listing.published_at is None:
        raise NotFoundError
    if not _is_public(session, listing):
        raise AppError(410, "no_longer_available", "This property is not available at the moment.")
    return listing


def _is_public(session: Session, listing: Property) -> bool:
    if listing.status == "sold":
        sold_at = repository.last_change_to(session, listing.id, "sold")
        return sold_at is not None and sold_at > _now() - MONTH
    return listing.status in rules.PUBLIC
