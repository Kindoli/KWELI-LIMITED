import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Connection, text


def names(client: TestClient, query: str) -> list[str]:
    response = client.get(f"/api/v1/locations?{query}")
    assert response.status_code == 200
    return [place["name"] for place in response.json()]


def test_popular_locations(client: TestClient) -> None:
    response = client.get("/api/v1/locations?popular=true")
    places = response.json()
    assert len(places) == 13
    kira = next(place for place in places if place["slug"] == "kira-town")
    assert kira.pop("id") > 0
    assert kira == {
        "name": "Kira Town",
        "slug": "kira-town",
        "district": "Wakiso",
        "is_popular": True,
        "listing_count": 0,
    }


def test_location_filters(client: TestClient) -> None:
    assert names(client, "district=mukono") == ["Mukono Town", "Seeta"]
    assert names(client, "q=KIRA") == ["Kira Town"]
    assert names(client, "country=UG&district=mukono&popular=false") == ["Seeta"]
    assert names(client, "q=%25%25") == []  # % is an ordinary character, not "match anything"


def test_places_in_inactive_countries_are_hidden(client: TestClient, connection: Connection) -> None:
    connection.execute(text("UPDATE countries SET is_active = false"))
    assert names(client, "") == []
    assert client.get("/api/v1/locations/kira-town").status_code == 404


@pytest.mark.parametrize(
    "query", ["q=a", "popular=perhaps", "district=Not a slug", "country=Uganda", "typo=1"]
)
def test_bad_filters_are_explained(client: TestClient, query: str) -> None:
    response = client.get(f"/api/v1/locations?{query}")
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert list(error["fields"]) == [query.split("=")[0]]


def test_location_page_without_listings(client: TestClient) -> None:
    response = client.get("/api/v1/locations/kira-town")
    assert response.json() == {
        "location": {"name": "Kira Town", "slug": "kira-town", "district": "Wakiso", "intro_text": None},
        "listing_count": 0,
        "typical_kinds": [],
    }


@pytest.mark.usefixtures("sample_data")
def test_location_page_counts_only_published_listings(client: TestClient, connection: Connection) -> None:
    page = client.get("/api/v1/locations/kira-town").json()
    assert (page["listing_count"], page["typical_kinds"]) == (1, ["land"])
    connection.execute(text("UPDATE properties SET status = 'paused' WHERE status = 'published'"))
    assert client.get("/api/v1/locations/kira-town").json()["listing_count"] == 0


def test_reference(client: TestClient) -> None:
    response = client.get("/api/v1/reference")
    assert response.headers["Cache-Control"] == "public, max-age=3600"
    body = response.json()
    assert [c["code"] for c in body["categories"]][:2] == ["residential_land", "commercial_land"]
    assert {"code": "villa", "name": "Villa", "kind": "home"} in body["categories"]
    assert "land" not in [c["code"] for c in body["categories"]]
    assert {"code": "water", "name": "Piped water", "applies_to": "both"} in body["amenities"]
    assert body["tenures"] == ["mailo", "freehold", "leasehold", "customary"]
    assert body["units"] == ["acre", "decimal", "sqm", "hectare"]
    assert body["limits"] == {"min_images": 5, "max_images": 30}
    assert body["document_versions"] == {"terms": "draft", "privacy": "draft"}
