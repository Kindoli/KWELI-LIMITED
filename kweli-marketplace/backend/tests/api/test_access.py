"""Who may call what, and protection against other websites."""

from collections.abc import Iterator

import pytest
from fastapi import Depends, FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy import Connection, text

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.core.dependencies import half_signed_in, public, require_role
from app.main import app, create_app
from tests.api.test_identity import log_in, register, turn_on_mfa


def functions(dependant: Dependant) -> Iterator[object]:
    yield dependant.call
    for child in dependant.dependencies:
        yield from functions(child)


def api_routes(application: FastAPI) -> list[APIRoute]:
    found: list[APIRoute] = []
    pending = list(application.routes)
    while pending:
        route = pending.pop()
        if isinstance(route, APIRoute):
            found.append(route)
        elif hasattr(route, "original_router"):
            pending.extend(route.original_router.routes)
        elif hasattr(route, "routes"):
            pending.extend(route.routes)
    return found


def test_every_endpoint_declares_who_may_call_it() -> None:
    routes = api_routes(app)
    assert len(routes) >= 20
    undeclared = [r.path for r in routes if not {public, half_signed_in} & set(functions(r.dependant))]
    assert undeclared == []


def test_only_these_endpoints_are_public() -> None:
    """Adding to this list is a decision, not an accident."""
    paths = {r.path for r in api_routes(app) if public in set(functions(r.dependant))}
    assert {path.removeprefix("/api/v1") for path in paths} == {
        "/health",
        "/health/ready",
        "/districts",
        "/locations",
        "/locations/{slug}",
        "/properties",
        "/properties/featured",
        "/properties/latest",
        "/properties/{id_or_slug}",
        "/properties/{property_id}/similar",
        "/sitemap",
        "/reference",
        "/auth/register",
        "/auth/verify-email",
        "/auth/login",
        "/auth/forgot-password",
        "/auth/reset-password",
    }


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        (None, set()),
        ("seller", {"seller"}),
        ("partner", {"partner"}),
        ("reviewer", {"reviewer"}),
        ("finance", {"finance"}),
        ("admin", {"reviewer", "finance", "admin"}),
    ],
)
def test_each_role_reaches_only_its_own_area(
    client: TestClient, connection: Connection, role: str | None, allowed: set[str]
) -> None:
    register(client)
    log_in(client)
    if role:
        connection.execute(
            text("INSERT INTO user_roles (user_id, role) SELECT id, :role FROM users"), {"role": role}
        )
    if role in ("partner", "reviewer", "finance", "admin"):
        turn_on_mfa(client)

    areas = create_app(get_settings())
    for name in ("seller", "partner", "reviewer", "finance", "admin"):
        areas.get(f"/{name}", dependencies=[Depends(require_role(name))])(lambda: "ok")
    areas.dependency_overrides[get_session] = app.dependency_overrides[get_session]
    with TestClient(areas, cookies=client.cookies) as visitor:
        reached = {
            name
            for name in ("seller", "partner", "reviewer", "finance", "admin")
            if visitor.get(f"/{name}").status_code == 200
        }
        assert reached == allowed
        visitor.cookies.clear()
        assert visitor.get("/seller").status_code == 401


@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "https://evil.example"},
        {"Origin": ""},
        {"Origin": "http://localhost:3000.evil.example"},
        {"X-KWELI-Request": ""},
    ],
)
def test_other_websites_cannot_make_changes(client: TestClient, headers: dict[str, str]) -> None:
    response = client.post("/api/v1/auth/login", json={}, headers=headers)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


def test_answers_are_not_kept_by_browsers(client: TestClient) -> None:
    assert client.get("/api/v1/auth/me").headers["Cache-Control"] == "no-store"


def test_cookies_are_strict_outside_development(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    register(client)
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SITE_URL", "https://example.test")
    strict = Settings()
    monkeypatch.setattr("app.core.dependencies.get_settings", lambda: strict)
    monkeypatch.setattr("app.modules.identity.router.get_settings", lambda: strict)
    cookies = log_in(client).headers.get_list("set-cookie")
    session = next(cookie for cookie in cookies if cookie.startswith("__Host-kweli_session="))
    for part in ("HttpOnly", "Secure", "SameSite=lax", "Path=/"):
        assert part in session
    assert "Domain" not in session
