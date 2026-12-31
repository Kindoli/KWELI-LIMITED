"""Rules for a listing that need no database, so they are easy to read and test."""

import math
import secrets
from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal

from app.modules.properties.models import Property, PropertyLocation

PUBLIC = ("published", "under_offer")
EDITABLE = ("draft", "changes_requested", "published", "paused", "under_offer", "expired")
APPROVED = ("published", "paused", "under_offer", "expired")  # a reviewer has accepted these once
UNFINISHED = ("draft", "changes_requested")

# What a seller may do. Decisions by reviewers come in Phase 7. See Workflow Design, section 2.
SELLER_CHANGES = {
    "draft": ("withdrawn",),
    "changes_requested": ("withdrawn",),
    "published": ("paused", "under_offer", "sold", "withdrawn"),
    "paused": ("published", "withdrawn"),
    "under_offer": ("published", "sold"),
    "expired": ("published", "withdrawn"),
    "rejected": ("draft",),
}

SQM_PER_UNIT = {
    "acre": Decimal("4046.856"),
    "decimal": Decimal("40.46856"),
    "sqm": Decimal(1),
    "hectare": Decimal(10000),
}


def to_sqm(size: Decimal, unit: str) -> Decimal:
    return (size * SQM_PER_UNIT[unit]).quantize(Decimal("0.01"), ROUND_HALF_UP)


def from_sqm(sqm: Decimal, unit: str) -> Decimal:
    """Back to the seller's unit. Three decimals are enough to show 25 decimals as 25, not 24.9999."""
    return (sqm / SQM_PER_UNIT[unit]).quantize(Decimal("0.001"), ROUND_HALF_UP)


def blur(latitude: Decimal, longitude: Decimal) -> tuple[Decimal, Decimal]:
    """A public point 300 to 900 metres away in a random direction.

    It is chosen once and stored. A new one for each visitor could be averaged to find the real place.
    """
    random = secrets.SystemRandom()
    distance = random.uniform(300, 900)
    angle = random.uniform(0, 2 * math.pi)
    metres_per_degree = 111_320
    north = distance * math.cos(angle) / metres_per_degree
    east = distance * math.sin(angle) / (metres_per_degree * math.cos(math.radians(float(latitude))))
    step = Decimal("0.0001")  # about 11 metres
    return (latitude + Decimal(north)).quantize(step), (longitude + Decimal(east)).quantize(step)


def price_moved_too_far(approved: Decimal, new: Decimal) -> bool:
    """More than 10% up or down from the price that a reviewer approved."""
    return abs(new - approved) > approved / 10


def missing_facts(listing: Property, place: PropertyLocation | None, kind: str) -> dict[str, str]:
    """What must still be filled in, with a sentence for each. Photographs are counted separately."""
    needs: Mapping[str, tuple[bool, str]] = {
        "title": (not listing.title, "Give the listing a title."),
        "description": (not listing.description, "Describe the property."),
        "price": (listing.price is None, "Set a price."),
        "land_size": (kind == "land" and listing.land_size_sqm is None, "Give the size of the land."),
        "bedrooms": (kind == "home" and listing.bedrooms is None, "Give the number of bedrooms."),
        "bathrooms": (kind == "home" and listing.bathrooms is None, "Give the number of bathrooms."),
        "tenure": (listing.tenure is None, "Choose how the land is held."),
        "lease_years_remaining": (
            listing.tenure == "leasehold" and listing.lease_years_remaining is None,
            "Give the years left on the lease.",
        ),
        "has_title": (listing.has_title is None, "Say whether there is a certificate of title."),
        "title_reference": (
            listing.has_title is True and listing.title_reference_encrypted is None,
            "Give the title reference. It stays private.",
        ),
        "no_title_reason": (
            listing.has_title is False and not listing.no_title_reason,
            "Explain why there is no certificate of title.",
        ),
        "has_encumbrances": (
            listing.has_encumbrances is None,
            "Say whether there is a mortgage, caveat or dispute.",
        ),
        "encumbrance_details": (
            listing.has_encumbrances is True and not listing.encumbrance_details,
            "Describe the mortgage, caveat or dispute.",
        ),
        "has_occupants": (listing.has_occupants is None, "Say whether anyone lives on or uses the property."),
        "occupant_details": (
            listing.has_occupants is True and not listing.occupant_details,
            "Describe who lives on or uses the property.",
        ),
        "location": (place is None, "Choose the district and place."),
        "address": (place is None or not place.address_private, "Give the address or directions."),
        "position": (place is None or place.latitude is None, "Add the map position."),
    }
    return {name: message for name, (is_missing, message) in needs.items() if is_missing}
