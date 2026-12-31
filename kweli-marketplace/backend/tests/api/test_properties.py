"""Sellers and listings: user stories US-11 and US-13 to US-15."""

import json
import uuid
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import Connection, text

from app.main import app
from app.seeds.sample import SELLER_ID
from tests.api.test_identity import EMAIL, expect, log_in, register
from tests.conftest import WEBSITE
from tests.unit.test_photos import picture

Files = dict[tuple[str, str], bytes]
API = "/api/v1/properties"
PLOT, VILLA, DRAFT = (f"20000000-0000-4000-8000-00000000000{n}" for n in (1, 2, 3))
SAMPLE_SELLER = "10000000-0000-4000-8000-000000000001"

COMPLETE: dict[str, Any] = {
    "title": "25 decimals in Kira",
    "description": "A level plot.\nClose to the main road.",
    "price": "180000000",
    "tenure": "mailo",
    "land_size": "25",
    "land_size_unit": "decimal",
    "has_title": True,
    "title_reference": "Kyadondo Block 1 Plot 2",
    "has_encumbrances": True,
    "encumbrance_details": "Mortgage with a bank",
    "has_occupants": False,
    "location": {
        "district": "wakiso",
        "place": "kira-town",
        "address": "Second turn after the market",
        "latitude": "0.397123",
        "longitude": "32.640456",
    },
    "amenities": ["water", "road_tarmac"],
    "features": [{"label": "Frontage", "value": "30 m"}],
}


def confirm_contacts(connection: Connection, email: str = EMAIL) -> None:
    connection.execute(
        text(
            "UPDATE users SET email_verified_at = now(), phone = '+256700000000', phone_verified_at = now()"
            " WHERE email = :email"
        ),
        {"email": email},
    )


def become_seller(client: TestClient, **changes: object) -> Response:
    body = {
        "category": "individual_owner",
        "display_name": "Amina K",
        "legal_name": "Amina Kato",
        "contact_email": EMAIL,
        "contact_phone": "+256700000000",
    }
    return client.post("/api/v1/sellers/register", json={**body, **changes})


@pytest.fixture
def seller(client: TestClient, connection: Connection, files: Files) -> TestClient:
    """Logged in, with a seller profile."""
    register(client, wants_to_sell=True)
    log_in(client)
    confirm_contacts(connection)
    assert become_seller(client).status_code == 201
    return client


@pytest.fixture
def sample_seller(client: TestClient, connection: Connection, files: Files, sample_data: None) -> TestClient:
    """Logged in as the owner of the sample listings, which are already published."""
    register(client)
    log_in(client)
    confirm_contacts(connection)
    connection.execute(
        text("INSERT INTO seller_members SELECT :seller, id, 'owner', now() FROM users WHERE email = :email"),
        {"seller": SAMPLE_SELLER, "email": EMAIL},
    )
    connection.execute(
        text("INSERT INTO user_roles (user_id, role) SELECT id, 'seller' FROM users WHERE email = :email"),
        {"email": EMAIL},
    )
    connection.execute(
        text(
            "UPDATE properties SET title_reference_encrypted = NULL, has_title = false,"
            " no_title_reason = 'Being processed' WHERE id = :id"
        ),
        {"id": PLOT},
    )
    return client


def seller_id(client: TestClient) -> str:
    return str(client.get("/api/v1/auth/me").json()["sellers"][0]["id"])


def draft(client: TestClient, category: str = "residential_land") -> dict[str, Any]:
    response = client.post(API, json={"seller_id": seller_id(client), "category_code": category})
    assert response.status_code == 201, response.text
    return dict(response.json())


def upload(client: TestClient, files: Files, data: bytes, purpose: str = "property_image") -> str:
    kind = "image/jpeg" if purpose == "property_image" else "application/pdf"
    body = {"purpose": purpose, "content_type": kind, "size_bytes": len(data)}
    link = client.post("/api/v1/uploads", json=body).json()
    files["uploads", link["upload_key"]] = data
    return str(link["upload_key"])


def add_photos(client: TestClient, files: Files, property_id: str, count: int) -> None:
    data = picture(1200, 900)
    for _ in range(count):
        response = client.post(
            f"{API}/{property_id}/images", json={"upload_key": upload(client, files, data)}
        )
        assert response.status_code == 201, response.text


def missing(listing: dict[str, Any]) -> list[str]:
    return [item["code"] for item in listing["missing_items"]]


# ---------- US-11 Become a seller ----------


def test_the_choice_to_sell_is_remembered(client: TestClient) -> None:
    register(client, wants_to_sell=True)
    log_in(client)
    assert client.get("/api/v1/users/me").json()["wants_to_sell"] is True


def test_a_seller_confirms_email_and_phone_first(client: TestClient, connection: Connection) -> None:
    register(client)
    log_in(client)
    expect(become_seller(client), 403, "verification_required")
    confirm_contacts(connection)
    profile = become_seller(client).json()
    assert (profile["slug"], profile["my_permission"], profile["seller_verified"]) == (
        "amina-k",
        "owner",
        False,
    )
    me = client.get("/api/v1/auth/me").json()
    assert me["user"]["roles"] == ["buyer", "seller"]
    assert me["sellers"] == [{"id": profile["id"], "display_name": "Amina K", "permission": "owner"}]
    assert client.get(f"/api/v1/sellers/{profile['id']}/private").json() == profile


def test_businesses_give_a_registration_number(seller: TestClient) -> None:
    fields = expect(become_seller(seller, category="agency"), 422, "validation_error")
    assert list(fields) == ["registration_number"]
    second = become_seller(seller, category="agency", registration_number="123").json()
    assert second["slug"].startswith("amina-k-")  # the first one has the short address


def test_a_country_that_is_not_open(seller: TestClient) -> None:
    assert list(expect(become_seller(seller, country_code="KE"), 422, "validation_error")) == ["country_code"]


# ---------- US-13 Create a listing ----------


def test_buyers_cannot_create_listings(client: TestClient, sample_data: None) -> None:
    register(client)
    log_in(client)
    body = {"seller_id": SAMPLE_SELLER, "category_code": "house"}
    expect(client.post(API, json=body), 403, "forbidden")


def test_nobody_can_list_for_another_seller(seller: TestClient, sample_data: None) -> None:
    body = {"seller_id": SAMPLE_SELLER, "category_code": "house"}
    expect(seller.post(API, json=body), 403, "forbidden")


def test_a_draft_keeps_each_step(seller: TestClient) -> None:
    listing = draft(seller)
    assert listing["status"] == "draft"
    assert "bedrooms" not in missing(listing)
    assert "land_size" in missing(listing)
    seller.patch(f"{API}/{listing['id']}", json={"title": "25 decimals in Kira"})
    seller.patch(f"{API}/{listing['id']}", json={"price": "180000000.50"})
    saved = seller.get(f"{API}/{listing['id']}/private").json()
    assert (saved["title"], saved["price"]) == ("25 decimals in Kira", "180000000.5")
    [row] = seller.get(f"{API}/mine").json()["items"]
    assert (row["id"], row["status"], row["cover_image_url"]) == (listing["id"], "draft", None)


def test_everything_sent_comes_back(seller: TestClient) -> None:
    listing = draft(seller)
    saved = seller.patch(f"{API}/{listing['id']}", json=COMPLETE).json()
    for name, value in COMPLETE.items():
        if name == "location":
            assert saved["location"] == {**value, "show_exact": False}
        elif name == "amenities":
            assert sorted(saved["amenities"]) == sorted(value)
        else:
            assert saved[name] == value, name
    assert missing(saved) == ["images"]


def test_homes_and_land_need_different_facts(seller: TestClient) -> None:
    home = draft(seller, "villa")
    assert {"bedrooms", "bathrooms"} <= set(missing(home))
    assert "land_size" not in missing(home)
    seller.patch(f"{API}/{home['id']}", json={"bedrooms": 4, "amenities": ["garden", "water"]})
    land = seller.patch(f"{API}/{home['id']}", json={"category_code": "residential_land"}).json()
    assert (land["bedrooms"], land["amenities"]) == (None, ["water"])
    fields = expect(
        seller.patch(f"{API}/{home['id']}", json={"amenities": ["garden"]}), 422, "validation_error"
    )
    assert list(fields) == ["amenities"]


def test_answers_that_no_longer_apply_are_removed(seller: TestClient) -> None:
    url = f"{API}/{draft(seller)['id']}"
    seller.patch(url, json={**COMPLETE, "tenure": "leasehold", "lease_years_remaining": 40})
    saved = seller.patch(
        url, json={"tenure": "freehold", "has_title": False, "has_encumbrances": False}
    ).json()
    names = ("lease_years_remaining", "title_reference", "encumbrance_details")
    assert [saved[name] for name in names] == [None, None, None]
    assert "no_title_reason" in missing(saved)


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"price": "0"}, "price"),
        ({"price": "1e20"}, "price"),
        ({"currency": "EUR"}, "currency"),
        ({"category_code": "car"}, "category_code"),
        ({"category_code": "land"}, "category_code"),
        ({"land_size": "5"}, "body"),
        ({"title": "abc"}, "title"),
        ({"status": "published"}, "status"),
        ({"staff_hold": False}, "staff_hold"),
        ({"location": {"district": "nowhere"}}, "location.district"),
        ({"location": {"district": "kampala", "place": "kira-town"}}, "location.place"),
        ({"location": {"district": "wakiso", "latitude": "0.3"}}, "location"),
        ({"location": {"district": "wakiso", "latitude": "32.6", "longitude": "0.3"}}, "location"),
        ({"features": [{"label": "A", "value": "1"}, {"label": "A", "value": "2"}]}, "features"),
    ],
)
def test_bad_facts(seller: TestClient, body: dict[str, object], field: str) -> None:
    response = seller.patch(f"{API}/{draft(seller)['id']}", json=body)
    assert list(expect(response, 422, "validation_error")) == [field]


def test_the_title_reference_is_encrypted(seller: TestClient, connection: Connection) -> None:
    seller.patch(f"{API}/{draft(seller)['id']}", json=COMPLETE)
    rows = connection.scalars(text("SELECT p::text FROM properties p")).all()
    assert "Kyadondo" not in " ".join(rows)
    assert b"Kyadondo" not in connection.scalar(text("SELECT title_reference_encrypted FROM properties"))


def test_the_public_point_stays_the_same(seller: TestClient, connection: Connection) -> None:
    url = f"{API}/{draft(seller)['id']}"
    query = text("SELECT public_latitude, public_longitude, latitude FROM property_locations")
    seller.patch(url, json=COMPLETE)
    first = connection.execute(query).one()
    seller.patch(url, json={**COMPLETE, "title": "Another title"})
    assert connection.execute(query).one() == first
    assert first.public_latitude != first.latitude
    seller.patch(url, json={"location": {**COMPLETE["location"], "show_exact": True}})
    assert connection.execute(query).one().public_latitude == first.latitude
    seller.patch(url, json={"location": COMPLETE["location"]})
    assert connection.execute(query).one().public_latitude != first.latitude


# ---------- Photographs and documents ----------


def test_photographs(seller: TestClient, files: Files, connection: Connection) -> None:
    listing = draft(seller)
    url = f"{API}/{listing['id']}"
    add_photos(seller, files, listing["id"], 3)
    images = seller.get(f"{url}/private").json()["images"]
    assert [image["is_cover"] for image in images] == [True, False, False]
    assert images[0]["url_800"].endswith("-800.webp")
    assert len(files) == 9  # three sizes of each, and the received files are gone

    first, second, third = (image["id"] for image in images)
    order = [
        {"id": third, "sort_order": 0, "alt_text": "The gate", "is_cover": True},
        {"id": first, "sort_order": 1, "alt_text": None, "is_cover": False},
        {"id": second, "sort_order": 2, "alt_text": None, "is_cover": False},
    ]
    saved = seller.patch(f"{url}/images", json={"images": order}).json()
    assert [(image["id"], image["is_cover"]) for image in saved] == [
        (third, True),
        (first, False),
        (second, False),
    ]
    two_covers = [{**row, "is_cover": True} for row in order]
    expect(seller.patch(f"{url}/images", json={"images": two_covers}), 422, "validation_error")
    expect(seller.patch(f"{url}/images", json={"images": order[:1]}), 422, "validation_error")

    assert seller.delete(f"{url}/images/{third}").status_code == 204
    images = seller.get(f"{url}/private").json()["images"]
    assert [(image["id"], image["is_cover"]) for image in images] == [(first, True), (second, False)]
    assert len(files) == 6
    expect(seller.delete(f"{url}/images/{uuid.uuid4()}"), 404, "not_found")

    assert seller.delete(url).status_code == 204
    assert files == {}
    expect(seller.get(f"{url}/private"), 404, "not_found")


def test_there_is_a_largest_number_of_photographs(
    seller: TestClient, files: Files, connection: Connection
) -> None:
    connection.execute(text("UPDATE platform_settings SET value = '2' WHERE key = 'max_listing_images'"))
    listing = draft(seller)
    add_photos(seller, files, listing["id"], 2)
    body = {"upload_key": upload(seller, files, picture(1200, 900))}
    expect(seller.post(f"{API}/{listing['id']}/images", json=body), 409, "image_limit")


def test_disguised_files_are_refused(seller: TestClient, files: Files) -> None:
    listing = draft(seller)
    program = b"MZ\x90\x00not a pdf"
    body = {
        "upload_key": upload(seller, files, program, "property_document"),
        "document_type": "certificate_of_title",
        "filename": "title.pdf",
    }
    expect(seller.post(f"{API}/{listing['id']}/documents", json=body), 422, "invalid_file")
    photo = {"upload_key": upload(seller, files, program)}
    expect(seller.post(f"{API}/{listing['id']}/images", json=photo), 422, "invalid_file")


@pytest.mark.parametrize(
    ("changes", "status", "code"),
    [
        ({"content_type": "image/svg+xml"}, 422, "invalid_file"),
        ({"content_type": "application/pdf"}, 422, "invalid_file"),
        ({"size_bytes": 15 * 1024 * 1024 + 1}, 413, "file_too_large"),
        ({"purpose": "anything"}, 422, "validation_error"),
    ],
)
def test_bad_upload_requests(seller: TestClient, changes: dict[str, object], status: int, code: str) -> None:
    body = {"purpose": "property_image", "content_type": "image/jpeg", "size_bytes": 1000}
    expect(seller.post("/api/v1/uploads", json={**body, **changes}), status, code)


def test_an_upload_belongs_to_the_person_and_purpose(seller: TestClient, files: Files) -> None:
    listing = draft(seller)
    files["uploads", f"{uuid.uuid4()}/property_image/x"] = picture()
    for owner, _ in [key.split("/", 1) for _, key in files]:
        body = {"upload_key": f"{owner}/property_image/x"}
        expect(seller.post(f"{API}/{listing['id']}/images", json=body), 422, "invalid_file")
    document = upload(seller, files, picture(), "property_document")
    expect(seller.post(f"{API}/{listing['id']}/images", json={"upload_key": document}), 422, "invalid_file")


def test_documents(seller: TestClient, files: Files, connection: Connection) -> None:
    listing = draft(seller)
    url = f"{API}/{listing['id']}/documents"
    body = {
        "upload_key": upload(seller, files, b"%PDF-1.7 content", "property_document"),
        "document_type": "certificate_of_title",
        "filename": "../title\n.pdf",
    }
    document = seller.post(url, json=body).json()
    assert document["original_filename"] == "../title.pdf"
    assert (document["content_type"], document["scan_status"]) == ("application/pdf", "pending")
    assert "key" not in json.dumps(document)
    [(container, name)] = files
    assert (container, name.startswith(f"properties/{listing['id']}/")) == ("private-docs", True)

    connection.execute(
        text(
            "WITH v AS (INSERT INTO verification_records (property_id, check_type, requested_by)"
            " SELECT p.id, 'document_review', p.created_by FROM properties p RETURNING id, requested_by)"
            " INSERT INTO verification_documents"
            " (verification_id, property_document_id, added_by, description)"
            " SELECT v.id, d.id, v.requested_by, 'Title' FROM v, property_documents d"
        )
    )
    expect(seller.delete(f"{url}/{document['id']}"), 409, "document_in_use")
    connection.execute(text("DELETE FROM verification_documents"))
    assert seller.delete(f"{url}/{document['id']}").status_code == 204
    assert files == {}


# ---------- US-14 Submit ----------


def test_submitting(seller: TestClient, files: Files, connection: Connection) -> None:
    listing = draft(seller)
    url = f"{API}/{listing['id']}"
    submit = {"declaration_accepted": True}
    assert "title" in expect(seller.post(f"{url}/submit", json=submit), 422, "listing_incomplete")

    seller.patch(url, json=COMPLETE)
    add_photos(seller, files, listing["id"], 4)
    fields = expect(seller.post(f"{url}/submit", json=submit), 422, "listing_incomplete")
    assert fields == {"images": "Add 1 more photograph."}

    add_photos(seller, files, listing["id"], 1)
    expect(seller.post(f"{url}/submit", json={"declaration_accepted": False}), 422, "validation_error")
    connection.execute(text("UPDATE users SET phone_verified_at = NULL"))
    expect(seller.post(f"{url}/submit", json=submit), 403, "verification_required")
    confirm_contacts(connection)

    sent = seller.post(f"{url}/submit", json=submit).json()
    assert sent["status"] == "submitted"
    assert sent["slug"] == f"25-decimals-in-kira-{listing['reference'][5:]}"
    assert [row["to_status"] for row in sent["status_history"]] == ["draft", "submitted"]
    who = connection.scalar(text("SELECT count(changed_by) FROM property_status_history"))
    assert who == 2
    assert connection.scalar(text("SELECT count(*) FROM audit_logs WHERE action = 'listing_submitted'")) == 1

    # Locked while KWELI looks at it, and not public
    expect(seller.patch(url, json={"title": "Changed title"}), 409, "not_editable")
    expect(seller.delete(f"{url}/images/{sent['images'][0]['id']}"), 409, "not_editable")
    expect(seller.delete(url), 409, "not_a_draft")
    expect(seller.patch(f"{url}/status", json={"status": "published"}), 409, "invalid_transition")
    expect(seller.get(f"{API}/{sent['slug']}"), 404, "not_found")


def test_a_listing_sent_back_can_be_corrected(
    seller: TestClient, files: Files, connection: Connection
) -> None:
    listing = draft(seller)
    url = f"{API}/{listing['id']}"
    seller.patch(url, json=COMPLETE)
    add_photos(seller, files, listing["id"], 5)
    slug = seller.post(f"{url}/submit", json={"declaration_accepted": True}).json()["slug"]
    connection.execute(text("UPDATE properties SET status = 'changes_requested'"))
    assert list(expect(seller.patch(url, json={"price": None}), 422, "listing_incomplete")) == ["price"]
    seller.patch(url, json={"title": "A better title", "tenure": "freehold"})
    again = seller.post(f"{url}/submit", json={"declaration_accepted": True}).json()
    assert (again["status"], again["slug"]) == ("submitted", slug)  # shared links keep working


# ---------- US-15 Keep it accurate ----------


def badges(client: TestClient, property_id: str) -> dict[str, bool]:
    return dict(client.get(f"{API}/{property_id}/private").json()["badges"])


def test_a_material_change_returns_to_review(sample_seller: TestClient, connection: Connection) -> None:
    connection.execute(
        text(
            "UPDATE properties SET title_reference_encrypted = 'x', has_title = false, no_title_reason = 'x'"
        )
    )
    url = f"{API}/{VILLA}"
    connection.execute(text("UPDATE properties SET title_reference_encrypted = NULL"))
    assert badges(sample_seller, VILLA)["kweli_verified"] is True
    change = {"tenure": "mailo"}
    response = sample_seller.patch(url, json=change)
    expect(response, 409, "material_change_confirmation_required")
    assert "(tenure)" in response.json()["error"]["message"]
    assert sample_seller.get(url).json()["tenure"] == "freehold"  # nothing was saved

    saved = sample_seller.patch(url, json={**change, "confirm_material_change": True}).json()
    assert (saved["status"], saved["tenure"]) == ("submitted", "mailo")
    assert saved["badges"] == {
        "seller_verified": True,
        "documents_reviewed": False,
        "independently_inspected": False,
        "kweli_verified": False,
    }
    assert saved["status_history"][-1]["reason"] == "Changed after approval: tenure"
    expect(sample_seller.get(url), 410, "no_longer_available")


@pytest.mark.parametrize("status", ["published", "paused", "under_offer", "expired"])
def test_no_state_lets_a_material_change_pass_unseen(
    sample_seller: TestClient, connection: Connection, status: str
) -> None:
    connection.execute(text("UPDATE properties SET status = :s WHERE id = :id"), {"s": status, "id": PLOT})
    body = {"land_size": "30", "land_size_unit": "decimal"}
    expect(sample_seller.patch(f"{API}/{PLOT}", json=body), 409, "material_change_confirmation_required")


def test_small_changes_stay_public_but_cannot_add_up(sample_seller: TestClient) -> None:
    url = f"{API}/{PLOT}"
    body = {"description": "New words", "price": "190000000", "land_size": "25", "land_size_unit": "decimal"}
    assert sample_seller.patch(url, json=body).json()["status"] == "published"
    assert sample_seller.get(url).json()["price"] == "190000000"
    # 5% more than the last price, but more than 10% above the approved one
    expect(
        sample_seller.patch(url, json={"price": "199000000"}), 409, "material_change_confirmation_required"
    )


def test_a_published_listing_keeps_its_facts_and_photographs(sample_seller: TestClient, files: Files) -> None:
    fields = expect(sample_seller.patch(f"{API}/{PLOT}", json={"title": None}), 422, "listing_incomplete")
    assert "title" in fields
    add_photos(sample_seller, files, PLOT, 5)
    image = sample_seller.get(f"{API}/{PLOT}/private").json()["images"][0]["id"]
    expect(sample_seller.delete(f"{API}/{PLOT}/images/{image}"), 409, "image_minimum")


def test_statuses_a_seller_may_choose(sample_seller: TestClient, connection: Connection) -> None:
    url = f"{API}/{PLOT}/status"

    def to(status: str, **more: str) -> Response:
        return sample_seller.patch(url, json={"status": status, **more})

    assert to("paused").json()["status"] == "paused"
    expect(sample_seller.get(f"{API}/{PLOT}"), 410, "no_longer_available")
    expect(to("sold"), 409, "invalid_transition")
    connection.execute(text("UPDATE properties SET staff_hold = true"))
    expect(to("published"), 403, "staff_hold")
    connection.execute(text("UPDATE properties SET staff_hold = false"))
    assert to("published").status_code == 200
    assert to("under_offer").status_code == 200
    assert sample_seller.get(f"{API}/{PLOT}").json()["status"] == "under_offer"
    assert to("published").status_code == 200
    assert list(expect(to("withdrawn"), 422, "validation_error")) == ["reason"]
    last = to("withdrawn", reason="Keeping it").json()["status_history"][-1]
    assert (last["to_status"], last["reason"]) == ("withdrawn", "Keeping it")
    expect(to("published"), 409, "invalid_transition")


def test_a_sold_listing_stays_visible_for_30_days(sample_seller: TestClient, connection: Connection) -> None:
    sample_seller.patch(f"{API}/{PLOT}/status", json={"status": "sold"})
    assert sample_seller.get(f"{API}/{PLOT}").json()["status"] == "sold"
    connection.execute(text("UPDATE property_status_history SET changed_at = now() - interval '31 days'"))
    expect(sample_seller.get(f"{API}/{PLOT}"), 410, "no_longer_available")


@pytest.mark.parametrize(("days", "allowed"), [(29, True), (31, False)])
def test_renewing_an_expired_listing(
    sample_seller: TestClient, connection: Connection, days: int, allowed: bool
) -> None:
    connection.execute(
        text(
            "UPDATE properties SET status = 'expired', expires_at = now() - make_interval(days => :days)"
            " WHERE id = :id"
        ),
        {"days": days, "id": PLOT},
    )
    response = sample_seller.patch(f"{API}/{PLOT}/status", json={"status": "published"})
    assert response.status_code == (200 if allowed else 409)
    if allowed:
        assert response.json()["expires_at"] > "2026"
        left = connection.scalar(
            text("SELECT extract(day FROM expires_at - now()) FROM properties WHERE id = :id"), {"id": PLOT}
        )
        assert left in (89, 90)


# ---------- Who sees what ----------

PRIVATE = {
    "address",
    "address_private",
    "title_reference",
    "no_title_reason",
    "encumbrance_details",
    "occupant_details",
    "contact_phone",
    "contact_email",
    "legal_name",
    "documents",
    "status_history",
}


def all_keys(value: object) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {key for item in value.values() for key in all_keys(item)}
    if isinstance(value, list):
        return {key for item in value for key in all_keys(item)}
    return set()


def test_the_public_page_holds_nothing_private(
    seller: TestClient, files: Files, connection: Connection
) -> None:
    listing = draft(seller)
    url = f"{API}/{listing['id']}"
    seller.patch(url, json=COMPLETE)
    add_photos(seller, files, listing["id"], 5)
    slug = seller.post(f"{url}/submit", json={"declaration_accepted": True}).json()["slug"]
    connection.execute(
        text(
            "UPDATE properties SET status = 'published', published_at = now(),"
            " expires_at = now() + interval '9 days'"
        )
    )
    with TestClient(app, headers=WEBSITE) as stranger:
        response = stranger.get(f"{API}/{slug}")
        assert stranger.get(url).json() == response.json()
    body = response.json()
    assert PRIVATE.isdisjoint(all_keys(body))
    for secret in ("Second turn", "Kyadondo", "Mortgage", "0.397123", "32.640456", "+256700000000", EMAIL):
        assert secret not in response.text
    assert body["encumbrances_declared"] is True  # buyers learn that it exists, not the details
    assert body["map"]["is_exact"] is False
    assert body["location_label"] == "Kira Town, Wakiso"
    assert body["land_size_sqm"] == "1011.71"
    assert [row["code"] for row in body["amenities"]] == ["water", "road_tarmac"]
    assert len(body["images"]) == 5


def test_public_checks_are_dated(client: TestClient, sample_data: None) -> None:
    body = client.get(f"{API}/sample-villa-entebbe-2").json()
    assert {check["type"] for check in body["checks"]} == {"document_review", "inspection", "kweli_verified"}
    assert all(check["performed_on"] and check["valid_until"] for check in body["checks"])
    assert body["seller"]["display_name"] == "Sample Agency"


def test_unknown_and_unfinished_listings_look_the_same(client: TestClient, sample_data: None) -> None:
    for name in (DRAFT, str(uuid.uuid4()), "no-such-page"):
        expect(client.get(f"{API}/{name}"), 404, "not_found")


def test_other_sellers_listings_are_not_found(seller: TestClient, files: Files, sample_data: None) -> None:
    url = f"{API}/{PLOT}"
    calls = [
        seller.get(f"{url}/private"),
        seller.patch(url, json={"title": "Mine now"}),
        seller.delete(f"{API}/{DRAFT}"),
        seller.post(f"{url}/submit", json={"declaration_accepted": True}),
        seller.patch(f"{url}/status", json={"status": "sold"}),
        seller.post(f"{url}/images", json={"upload_key": "x"}),
        seller.patch(f"{url}/images", json={"images": [{"id": PLOT, "sort_order": 0, "is_cover": True}]}),
        seller.delete(f"{url}/images/{PLOT}"),
        seller.post(f"{url}/documents", json={"upload_key": "x", "document_type": "other", "filename": "x"}),
        seller.delete(f"{url}/documents/{PLOT}"),
        seller.get(f"/api/v1/sellers/{SAMPLE_SELLER}/private"),
    ]
    assert [call.status_code for call in calls] == [404] * len(calls)
    assert seller.get(f"{API}/mine").json()["total"] == 0


def test_agents_manage_only_their_own_listings(sample_seller: TestClient, connection: Connection) -> None:
    connection.execute(
        text("UPDATE seller_members SET permission = 'agent' WHERE user_id <> :id"), {"id": SELLER_ID}
    )
    assert sample_seller.get(f"{API}/mine").json()["total"] == 0
    expect(sample_seller.get(f"{API}/{PLOT}/private"), 404, "not_found")
    own = sample_seller.post(API, json={"seller_id": SAMPLE_SELLER, "category_code": "house"}).json()
    assert [row["id"] for row in sample_seller.get(f"{API}/mine").json()["items"]] == [own["id"]]


def test_a_suspended_seller_can_do_nothing(sample_seller: TestClient, connection: Connection) -> None:
    connection.execute(text("UPDATE seller_profiles SET status = 'suspended'"))
    expect(sample_seller.get(f"{API}/{PLOT}/private"), 404, "not_found")
    assert sample_seller.get("/api/v1/auth/me").json()["sellers"] == []


def test_the_list_can_be_filtered(sample_seller: TestClient) -> None:
    page = sample_seller.get(f"{API}/mine").json()
    assert (page["total"], page["page"], page["page_size"]) == (3, 1, 24)
    assert sample_seller.get(f"{API}/mine?status=draft").json()["total"] == 1
    assert sample_seller.get(f"{API}/mine?page=2").json()["items"] == []
