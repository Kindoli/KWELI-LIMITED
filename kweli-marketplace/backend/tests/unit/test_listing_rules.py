"""Rules for listings that need no database."""

import math
from decimal import Decimal as D

import pytest

from app.core.text import clean_paragraphs, slugify
from app.modules.properties import rules


@pytest.mark.parametrize(
    ("size", "unit", "sqm"),
    [
        ("1", "acre", "4046.86"),
        ("25", "decimal", "1011.71"),
        ("0.5", "hectare", "5000"),
        ("600", "sqm", "600"),
    ],
)
def test_sizes_survive_the_round_trip(size: str, unit: str, sqm: str) -> None:
    assert rules.to_sqm(D(size), unit) == D(sqm)
    assert rules.from_sqm(D(sqm), unit) == D(size)


@pytest.mark.parametrize(
    ("new", "too_far"), [("100", False), ("110", False), ("110.01", True), ("90", False), ("89.99", True)]
)
def test_price_change_above_ten_percent(new: str, too_far: bool) -> None:
    assert rules.price_moved_too_far(D(100), D(new)) is too_far


def test_the_public_point_is_near_but_never_exact() -> None:
    latitude, longitude = D("0.397000"), D("32.640000")
    points = {rules.blur(latitude, longitude) for _ in range(200)}
    assert len(points) > 150
    for lat, lon in points:
        north = float(lat - latitude) * 111_320
        east = float(lon - longitude) * 111_320 * math.cos(math.radians(0.397))
        assert 280 < math.hypot(north, east) < 920


def test_sellers_cannot_publish_a_listing_that_was_never_approved() -> None:
    for status in ("draft", "submitted", "changes_requested", "rejected", "sold", "withdrawn"):
        assert "published" not in rules.SELLER_CHANGES.get(status, ())
    assert "submitted" not in rules.SELLER_CHANGES


@pytest.mark.parametrize(
    ("title", "slug"),
    [("25 decimals in Kira!", "25-decimals-in-kira"), ("Môtel  – 2", "motel-2"), ("???", "")],
)
def test_page_addresses(title: str, slug: str) -> None:
    assert slugify(title) == slug


def test_paragraphs_keep_lines_but_lose_hidden_characters() -> None:
    assert clean_paragraphs(" one\r\n\u202etwo\x00\n") == "one\ntwo"
