"""Search, places and similar listings: user stories US-01, US-02 and US-26."""

import time
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Connection, text

from app.seeds.sample_bulk import replace_extra

API = "/api/v1/properties"
PLOT, VILLA, DRAFT = (f"20000000-0000-4000-8000-00000000000{n}" for n in (1, 2, 3))
ADMIN = "00000000-0000-4000-8000-000000000001"

pytestmark = pytest.mark.usefixtures("sample_data")


@pytest.fixture
def many(connection: Connection, sample_data: None) -> None:
    """240 invented listings beside the two published samples."""
    replace_extra(connection, 240)


def find(client: TestClient, address: str = "") -> dict[str, Any]:
    response = client.get(f"{API}?{address}")
    assert response.status_code == 200, response.text
    return dict(response.json())


def ids(result: dict[str, Any]) -> set[str]:
    return {item["id"] for item in result["items"]}


def feature(
    connection: Connection, property_id: str, starts: str = "now()", ends: str = "'infinity'"
) -> None:
    connection.execute(
        text(
            "INSERT INTO featured_listings (property_id, requested_by, starts_at, ends_at,"  # noqa: S608
            f" agreed_price, status, activated_by)"
            f" VALUES ('{property_id}', '{ADMIN}', {starts}, {ends}, 0, 'active', '{ADMIN}')"
        )
    )


def test_only_published_listings_appear(client: TestClient, connection: Connection) -> None:
    assert ids(find(client)) == {PLOT, VILLA}
    connection.execute(text("UPDATE properties SET status = 'paused' WHERE id = :id"), {"id": PLOT})
    result = find(client)
    assert (ids(result), result["total"]) == ({VILLA}, 1)
    assert ids(find(client, "q=Kira")) == set()


def test_a_card_holds_nothing_private(client: TestClient) -> None:
    [card] = find(client, "q=Kira")["items"]
    assert (card["price"], card["location_label"]) == ("180000000.00", "Kira Town, Wakiso")
    private = {"title_reference", "address", "latitude", "encumbrance_details", "seller_id"}
    assert not private & card.keys()


@pytest.mark.parametrize(
    ("address", "expected"),
    [
        ("q=Kira", {PLOT}),
        ("q=entebbe villa", {VILLA}),
        ("q=villas", {VILLA}),
        ("q=land for sale in Kira", {PLOT}),
        ("q=house in Kira", set()),
        ("q=wakiso", {PLOT, VILLA}),
        ("q=garden", {VILLA}),
        ("q=for sale", {PLOT, VILLA}),
        ("q=%27%22%26|!()", {PLOT, VILLA}),
        ("kind=land", {PLOT}),
        ("kind=land&price_max=180000000", {PLOT}),
        ("kind=land&price_max=179999999", set()),
        ("price_min=1000000000", {VILLA}),
        ("price_min=1&currency=USD", set()),
        ("category=villa&category=house", {VILLA}),
        ("location=kira-town", {PLOT}),
        ("location=kira-town&location=entebbe-town", {PLOT, VILLA}),
        ("district=wakiso", {PLOT, VILLA}),
        ("district=mukono", set()),
        ("district=mukono&location=kira-town", set()),
        ("land_min_sqm=1500", {VILLA}),
        ("land_max_sqm=1500", {PLOT}),
        ("bedrooms_min=5&bathrooms_min=4", {VILLA}),
        ("bedrooms_min=6", set()),
        ("tenure=mailo&tenure=leasehold", {PLOT}),
        ("status=seller_verified", {PLOT, VILLA}),
        ("status=documents_reviewed&status=independently_inspected", {VILLA}),
        ("amenities=lake_view&amenities=garden", {VILLA}),
        ("amenities=lake_view&amenities=road_tarmac", set()),
        ("is_luxury=true", {VILLA}),
    ],
)
def test_filters(client: TestClient, address: str, expected: set[str]) -> None:
    result = find(client, address)
    assert ids(result) == expected
    assert result["total"] == len(expected)


def test_an_expired_check_no_longer_matches(client: TestClient, connection: Connection) -> None:
    connection.execute(
        text(
            "UPDATE verification_records SET valid_until = current_date - 1"
            " WHERE check_type = 'document_review'"
        )
    )
    assert ids(find(client, "status=documents_reviewed")) == set()


def test_a_reference_number_finds_its_listing(client: TestClient) -> None:
    reference = client.get(f"{API}/{VILLA}").json()["reference"]
    assert ids(find(client, f"q={reference.lower()}")) == {VILLA}


@pytest.mark.parametrize(
    "address",
    [
        "price_min=2&price_max=1",
        "price_max=-1",
        "price_max=cheap",
        "q=a",
        "kind=car",
        "sort=relevance",
        "sort=random",
        "page=0",
        "page=51",
        "page_size=61",
        "colour=green",
        "location=../etc",
    ],
)
def test_wrong_filters_are_explained(client: TestClient, address: str) -> None:
    response = client.get(f"{API}?{address}")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


@pytest.mark.usefixtures("many")
@pytest.mark.parametrize(
    ("sort", "key", "downwards"),
    [
        ("price_asc", "price", False),
        ("price_desc", "price", True),
        ("size_asc", "land_size_sqm", False),
        ("size_desc", "land_size_sqm", True),
        ("newest", "published_at", True),
    ],
)
def test_sorting_and_pages(client: TestClient, sort: str, key: str, downwards: bool) -> None:
    items: list[dict[str, Any]] = []
    for page in range(1, 6):
        result = find(client, f"sort={sort}&page={page}&page_size=60")
        assert result["total"] == 242
        items += result["items"]
    assert len({item["id"] for item in items}) == len(items) == 242  # nothing repeated or lost
    values = [item[key] if key == "published_at" else float(item[key]) for item in items]
    assert values == sorted(values, reverse=downwards)


def test_dollars_come_after_shillings_when_sorting_by_price(
    client: TestClient, connection: Connection
) -> None:
    connection.execute(
        text("UPDATE properties SET currency = 'USD', price = 5 WHERE id = :id"), {"id": VILLA}
    )
    assert [item["id"] for item in find(client, "sort=price_asc")["items"]] == [PLOT, VILLA]
    assert [item["id"] for item in find(client, "sort=price_asc&currency=USD")["items"]] == [VILLA, PLOT]


@pytest.mark.usefixtures("many")
def test_the_best_match_comes_first(client: TestClient, connection: Connection) -> None:
    connection.execute(
        text("UPDATE properties SET description = 'Near a villa', published_at = now() WHERE id = :id"),
        {"id": PLOT},
    )
    items = find(client, "q=villa&page_size=60")["items"]
    assert items[-1]["id"] == PLOT  # the word is only in its description
    assert find(client, "q=villa&sort=newest")["items"][0]["id"] in (PLOT, VILLA)


def test_featured_listings_are_labelled(client: TestClient, connection: Connection) -> None:
    assert client.get(f"{API}/featured").json() == []
    feature(connection, VILLA)
    assert [item["id"] for item in client.get(f"{API}/featured").json()] == [VILLA]
    assert client.get(f"{API}/{VILLA}").json()["is_featured"] is True
    result = find(client, "kind=home")
    assert [item["id"] for item in result["featured"]] == [VILLA]
    assert result["items"][0]["is_featured"] is True
    assert find(client, "kind=land")["featured"] == []  # a promotion never appears where it does not fit


def test_a_promotion_ends_by_itself_and_never_shows_a_paused_listing(
    client: TestClient, connection: Connection
) -> None:
    feature(connection, VILLA, "now() - interval '2 days'", "now() - interval '1 day'")
    feature(connection, PLOT)
    connection.execute(text("UPDATE properties SET status = 'paused' WHERE id = :id"), {"id": PLOT})
    assert client.get(f"{API}/featured").json() == []


def test_latest(client: TestClient, connection: Connection) -> None:
    connection.execute(
        text("UPDATE properties SET published_at = now() - interval '1 day' WHERE id = :id"), {"id": VILLA}
    )
    assert [item["id"] for item in client.get(f"{API}/latest").json()] == [PLOT, VILLA]
    assert len(client.get(f"{API}/latest?limit=1").json()) == 1


@pytest.mark.usefixtures("many")
def test_similar_listings(client: TestClient) -> None:
    items = client.get(f"{API}/{PLOT}/similar").json()
    assert len(items) == 4
    for item in items:
        assert item["id"] != PLOT
        assert item["kind"] == "land"
        assert item["location_label"].endswith("Wakiso")
        assert 126_000_000 <= float(item["price"]) <= 234_000_000


def test_similar_needs_a_public_listing(client: TestClient) -> None:
    assert client.get(f"{API}/{DRAFT}/similar").status_code == 404
    assert client.get(f"{API}/{PLOT}/similar").json() == []


@pytest.mark.usefixtures("many")
def test_places_show_how_many_listings_they_have(client: TestClient) -> None:
    places = {place["slug"]: place for place in client.get("/api/v1/locations").json()}
    for slug in ("kira-town", "entebbe-town", "kololo"):
        assert places[slug]["listing_count"] == find(client, f"location={slug}")["total"] > 0


def test_sitemap(client: TestClient, connection: Connection) -> None:
    sitemap = client.get("/api/v1/sitemap").json()
    assert len(sitemap["properties"]) == 2
    assert sitemap["places"] == []  # one listing is not enough for a useful page
    connection.execute(text("UPDATE properties SET status = 'withdrawn' WHERE id = :id"), {"id": PLOT})
    assert len(client.get("/api/v1/sitemap").json()["properties"]) == 1
    replace_extra(connection, 240)
    assert "kira-town" in client.get("/api/v1/sitemap").json()["places"]


def test_too_many_searches_are_refused(client: TestClient) -> None:
    codes = [client.get(API).status_code for _ in range(121)]
    assert codes[:120] == [200] * 120
    assert codes[120] == 429


def test_ten_thousand_listings_stay_fast(client: TestClient, connection: Connection) -> None:
    replace_extra(connection, 10_000)
    connection.execute(text("ANALYZE"))
    slowest = {}
    for address in (
        "",
        "kind=land&location=kira-town&price_max=200000000&sort=price_asc",
        "q=villa in entebbe",
        "status=documents_reviewed&amenities=water&page=50",
        "bedrooms_min=3&sort=size_desc",
    ):
        started = time.perf_counter()
        assert find(client, address)["total"] > 0
        slowest[address] = time.perf_counter() - started
    assert max(slowest.values()) < 0.3, slowest
