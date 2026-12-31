"""Accounts and logins: user stories US-08 and US-09."""

import re
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pyotp
import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import Connection, text
from sqlalchemy.orm import Session

from app.core.security import decrypt
from app.modules.identity import service
from app.seeds.create_admin import save_admin

EMAIL = "amina@example.com"
PASSWORD = "seven quiet herons"
NEW_PASSWORD = "eleven loud kettles"
COOKIE = "kweli_session"

Clock = Callable[[timedelta], None]


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    """Moves the time that the account rules see."""
    moved = timedelta()

    def forward(by: timedelta) -> None:
        nonlocal moved
        moved += by

    monkeypatch.setattr(service, "_now", lambda: datetime.now(UTC) + moved)
    return forward


def register(client: TestClient, **changes: object) -> Response:
    body = {
        "email": EMAIL,
        "password": PASSWORD,
        "full_name": "Amina K",
        "accept_terms_version": "draft",
        "accept_privacy_version": "draft",
    }
    return client.post("/api/v1/auth/register", json={**body, **changes})


def log_in(client: TestClient, password: str = PASSWORD, email: str = EMAIL) -> Response:
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def secrets_sent(connection: Connection, template: str) -> list[str]:
    """The links or codes in waiting messages, oldest first."""
    rows = connection.scalars(
        text("SELECT payload->>'secret' FROM notifications WHERE template = :t ORDER BY created_at, ctid"),
        {"t": template},
    )
    return [decrypt(row.encode()) for row in rows]


def count(connection: Connection, what: str) -> int:
    return int(connection.execute(text(f"SELECT count(*) FROM {what}")).scalar_one())  # noqa: S608


def expect(response: Response, status: int, code: str) -> dict[str, str]:
    assert response.status_code == status, response.text
    error = response.json()["error"]
    assert error["code"] == code
    return dict(error.get("fields", {}))


@pytest.fixture
def member(client: TestClient) -> TestClient:
    """A registered and logged-in buyer."""
    assert register(client).status_code == 202
    assert log_in(client).status_code == 200
    return client


# ---------- US-08 Join ----------


def test_register_confirm_and_log_in(client: TestClient, connection: Connection) -> None:
    response = register(client, marketing=True, country_code="GB")
    assert (response.status_code, response.text) == (202, "null")
    [link] = secrets_sent(connection, "verify_email")
    assert client.post("/api/v1/auth/verify-email", json={"token": link}).status_code == 204

    response = log_in(client, email="AMINA@example.com")
    body = response.json()
    assert body["mfa_required"] is False
    user = client.get("/api/v1/auth/me").json()["user"]
    assert user == body["user"]
    assert {k: v for k, v in user.items() if k != "id"} == {
        "email": EMAIL,
        "full_name": "Amina K",
        "phone": None,
        "country_code": "GB",
        "roles": ["buyer"],
        "email_verified": True,
        "phone_verified": False,
        "mfa_enabled": False,
        "wants_to_sell": False,
        "status": "active",
    }
    consents = connection.execute(
        text("SELECT purpose, document_version, granted FROM consent_records ORDER BY purpose")
    ).all()
    assert [tuple(row) for row in consents] == [
        ("marketing", "draft", True),
        ("privacy", "draft", True),
        ("terms", "draft", True),
    ]


def test_an_email_link_works_once_and_for_24_hours(
    client: TestClient, connection: Connection, clock: Clock
) -> None:
    register(client)
    [link] = secrets_sent(connection, "verify_email")
    clock(timedelta(hours=24, minutes=1))
    expect(client.post("/api/v1/auth/verify-email", json={"token": link}), 400, "invalid_token")
    clock(-timedelta(hours=1))
    assert client.post("/api/v1/auth/verify-email", json={"token": link}).status_code == 204
    expect(client.post("/api/v1/auth/verify-email", json={"token": link}), 400, "invalid_token")


def test_registering_twice_gives_the_same_answer_and_tells_the_owner(
    client: TestClient, connection: Connection
) -> None:
    first = register(client)
    second = register(client, email=EMAIL.upper(), password=NEW_PASSWORD)
    assert (first.status_code, first.content) == (second.status_code, second.content)
    assert count(connection, "users") == 1
    assert count(connection, "notifications WHERE template = 'account_exists'") == 1
    assert log_in(client, PASSWORD).status_code == 200


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"password": "short"}, "password"),
        ({"password": "1q2w3e4r5t6y"}, "password"),  # common
        ({"password": "aaaaaaaaaaaaaaa"}, "password"),
        ({"password": "Amina@Example.com"}, "password"),
        ({"password": "x" * 129}, "password"),
        ({"email": "not-an-email"}, "email"),
        ({"full_name": " A "}, "full_name"),
        ({"full_name": "Amina\nBcc: x"}, "full_name"),
        ({"country_code": "Uganda"}, "country_code"),
        ({"role": "admin"}, "role"),
    ],
)
def test_bad_registrations(client: TestClient, changes: dict[str, object], field: str) -> None:
    response = register(client, **changes)
    assert list(expect(response, 422, "validation_error")) == [field]
    assert PASSWORD not in response.text


def test_old_terms_are_refused(client: TestClient) -> None:
    expect(register(client, accept_terms_version="2020-01"), 400, "invalid_document_version")


def test_passwords_and_tokens_are_never_stored_as_typed(client: TestClient, connection: Connection) -> None:
    register(client)
    log_in(client)
    [link] = secrets_sent(connection, "verify_email")
    stored = " ".join(
        str(connection.execute(text(f"SELECT array_agg(t::text) FROM {table} t")).scalar_one())  # noqa: S608
        for table in ("users", "user_tokens", "user_sessions", "notifications")
    )
    assert "$argon2id$" in stored
    for secret in (PASSWORD, link, client.cookies[COOKIE]):
        assert secret not in stored
        assert secret.encode().hex() not in stored


def test_the_email_link_can_be_sent_again(member: TestClient, connection: Connection) -> None:
    for _ in range(3):
        assert member.post("/api/v1/auth/verify-email/resend").status_code == 202
    expect(member.post("/api/v1/auth/verify-email/resend"), 429, "rate_limited")
    links = secrets_sent(connection, "verify_email")
    assert len(links) == 4
    expect(member.post("/api/v1/auth/verify-email", json={"token": links[0]}), 400, "invalid_token")
    assert member.post("/api/v1/auth/verify-email", json={"token": links[-1]}).status_code == 204


def send_code(client: TestClient, phone: str = "+256 700 000-000") -> Response:
    return client.post("/api/v1/auth/phone/send-code", json={"phone": phone})


def test_phone_code(member: TestClient, connection: Connection) -> None:
    assert send_code(member).status_code == 202
    [code] = secrets_sent(connection, "phone_code")
    assert re.fullmatch(r"\d{6}", code)
    assert member.post("/api/v1/auth/phone/verify", json={"code": code}).status_code == 204
    user = member.get("/api/v1/users/me").json()
    assert (user["phone"], user["phone_verified"]) == ("+256700000000", True)
    expect(member.post("/api/v1/auth/phone/verify", json={"code": code}), 400, "invalid_code")

    user = member.patch("/api/v1/users/me", json={"phone": "+447700900000"}).json()
    assert user["phone_verified"] is False


def test_five_wrong_codes_need_a_new_code(member: TestClient, connection: Connection) -> None:
    send_code(member)
    [code] = secrets_sent(connection, "phone_code")
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(5):
        expect(member.post("/api/v1/auth/phone/verify", json={"code": wrong}), 400, "invalid_code")
    expect(member.post("/api/v1/auth/phone/verify", json={"code": code}), 400, "invalid_code")
    send_code(member)
    code = secrets_sent(connection, "phone_code")[-1]
    assert member.post("/api/v1/auth/phone/verify", json={"code": code}).status_code == 204


def test_a_code_lasts_ten_minutes_and_belongs_to_one_number(
    member: TestClient, connection: Connection, clock: Clock
) -> None:
    send_code(member)
    [code] = secrets_sent(connection, "phone_code")
    clock(timedelta(minutes=11))
    expect(member.post("/api/v1/auth/phone/verify", json={"code": code}), 400, "invalid_code")
    clock(-timedelta(minutes=11))
    member.patch("/api/v1/users/me", json={"phone": "+447700900000"})
    expect(member.post("/api/v1/auth/phone/verify", json={"code": code}), 400, "invalid_code")


def test_text_messages_are_limited(member: TestClient, connection: Connection) -> None:
    for _ in range(3):
        assert send_code(member).status_code == 202
    response = send_code(member, "+447700900000")
    expect(response, 429, "rate_limited")
    assert 0 < int(response.headers["Retry-After"]) <= 3600


def test_the_whole_site_has_a_daily_text_limit(member: TestClient, connection: Connection) -> None:
    connection.execute(text("UPDATE platform_settings SET value = '1' WHERE key = 'sms_daily_limit'"))
    assert send_code(member).status_code == 202
    expect(send_code(member), 429, "rate_limited")


@pytest.mark.parametrize("phone", ["0700000000", "+0700000000", "+256", "+256abc00000", ""])
def test_bad_phone_numbers(member: TestClient, phone: str) -> None:
    assert list(expect(send_code(member, phone), 422, "validation_error")) == ["phone"]


# ---------- US-09 Log in safely ----------


def test_unknown_email_and_wrong_password_get_the_same_answer(client: TestClient) -> None:
    register(client)
    answers = [log_in(client, "wrong wrong wrong"), log_in(client, email="nobody@example.com")]
    for answer in answers:
        expect(answer, 401, "invalid_credentials")
        assert "set-cookie" not in answer.headers
    assert answers[0].json()["error"]["message"] == answers[1].json()["error"]["message"]


def test_five_failures_delay_further_attempts(client: TestClient) -> None:
    register(client)
    for _ in range(5):
        expect(log_in(client, "wrong wrong wrong"), 401, "invalid_credentials")
    expect(log_in(client), 429, "rate_limited")


def test_a_success_forgets_earlier_failures(client: TestClient) -> None:
    register(client)
    for _ in range(3):
        for _ in range(4):
            log_in(client, "wrong wrong wrong")
        assert log_in(client).status_code == 200


def test_the_cookie_cannot_be_read_by_scripts(client: TestClient) -> None:
    register(client)
    cookies = log_in(client).headers.get_list("set-cookie")
    session = next(cookie for cookie in cookies if cookie.startswith(COOKIE))
    assert "HttpOnly" in session
    assert "SameSite=lax" in session


def test_reset_gives_nothing_away_and_ends_every_session(member: TestClient, connection: Connection) -> None:
    old_cookie = member.cookies[COOKIE]
    known = member.post("/api/v1/auth/forgot-password", json={"email": EMAIL})
    unknown = member.post("/api/v1/auth/forgot-password", json={"email": "nobody@example.com"})
    assert (known.status_code, known.content) == (unknown.status_code, unknown.content) == (202, b"null")
    [link] = secrets_sent(connection, "reset_password")

    weak = {"token": link, "new_password": "short"}
    assert list(expect(member.post("/api/v1/auth/reset-password", json=weak), 422, "validation_error")) == [
        "new_password"
    ]
    body = {"token": link, "new_password": NEW_PASSWORD}
    assert member.post("/api/v1/auth/reset-password", json=body).status_code == 204
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")
    expect(member.post("/api/v1/auth/reset-password", json=body), 400, "invalid_token")

    expect(log_in(member), 401, "invalid_credentials")
    assert log_in(member, NEW_PASSWORD).status_code == 200
    assert member.cookies[COOKIE] != old_cookie
    assert member.get("/api/v1/users/me").json()["email_verified"] is True
    assert count(connection, "notifications WHERE template = 'password_changed'") == 1


def test_a_reset_link_lasts_one_hour(client: TestClient, connection: Connection, clock: Clock) -> None:
    register(client)
    client.post("/api/v1/auth/forgot-password", json={"email": EMAIL})
    [link] = secrets_sent(connection, "reset_password")
    clock(timedelta(minutes=61))
    body = {"token": link, "new_password": NEW_PASSWORD}
    expect(client.post("/api/v1/auth/reset-password", json=body), 400, "invalid_token")


def test_an_email_link_cannot_reset_a_password(client: TestClient, connection: Connection) -> None:
    register(client)
    [link] = secrets_sent(connection, "verify_email")
    body = {"token": link, "new_password": NEW_PASSWORD}
    expect(client.post("/api/v1/auth/reset-password", json=body), 400, "invalid_token")


def test_changing_the_password_ends_other_sessions(member: TestClient) -> None:
    other_device = member.cookies[COOKIE]
    log_in(member)
    wrong = {"current_password": "wrong wrong wrong", "new_password": NEW_PASSWORD}
    fields = expect(member.post("/api/v1/users/me/password", json=wrong), 400, "invalid_credentials")
    assert list(fields) == ["current_password"]
    body = {"current_password": PASSWORD, "new_password": NEW_PASSWORD}
    assert member.post("/api/v1/users/me/password", json=body).status_code == 204
    assert member.get("/api/v1/auth/me").status_code == 200
    member.cookies.set(COOKIE, other_device, domain="testserver.local", path="/")
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_log_out(member: TestClient) -> None:
    cookie = member.cookies[COOKIE]
    assert member.post("/api/v1/auth/logout").status_code == 204
    assert COOKIE not in member.cookies
    member.cookies.set(COOKIE, cookie, domain="testserver.local", path="/")
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_refresh_replaces_the_cookie(member: TestClient) -> None:
    old = member.cookies[COOKIE]
    response = member.post("/api/v1/auth/refresh")
    ends = datetime.fromisoformat(response.json()["expires_at"]) - datetime.now(UTC)
    assert timedelta(days=6, hours=23) < ends <= timedelta(days=7)
    assert member.cookies[COOKIE] != old
    assert member.get("/api/v1/auth/me").status_code == 200
    member.cookies.set(COOKIE, old, domain="testserver.local", path="/")
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_buyer_sessions_end_after_7_idle_days(member: TestClient, clock: Clock) -> None:
    clock(timedelta(days=6))
    assert member.get("/api/v1/auth/me").status_code == 200
    clock(timedelta(days=7, minutes=1))
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_buyer_sessions_end_after_30_days_even_if_used(member: TestClient, clock: Clock) -> None:
    for _ in range(5):
        clock(timedelta(days=5, hours=23))
        assert member.get("/api/v1/auth/me").status_code == 200
    clock(timedelta(hours=6))
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_a_suspended_account_is_shut_out_at_once(member: TestClient, connection: Connection) -> None:
    connection.execute(text("UPDATE users SET status = 'suspended'"))
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")
    expect(log_in(member), 403, "account_suspended")
    expect(log_in(member, "wrong wrong wrong"), 401, "invalid_credentials")


def test_profile_changes(member: TestClient) -> None:
    user = member.patch("/api/v1/users/me", json={"full_name": " Amina Kato ", "country_code": None}).json()
    assert user["full_name"] == "Amina Kato"
    for bad in ({"full_name": None}, {"email": "x@example.com"}, {"status": "active"}):
        assert member.patch("/api/v1/users/me", json=bad).status_code == 422


# ---------- Two-step login ----------


@pytest.fixture
def admin(client: TestClient, connection: Connection) -> TestClient:
    """An administrator who has entered only a password."""
    with Session(connection, join_transaction_mode="create_savepoint") as session, session.begin():
        save_admin(session, EMAIL, "Amina K", PASSWORD)
    assert log_in(client).json()["mfa_required"] is True
    return client


def turn_on_mfa(client: TestClient, clock_offset: timedelta = timedelta()) -> pyotp.TOTP:
    totp = pyotp.TOTP(client.post("/api/v1/auth/mfa/setup").json()["secret"])
    response = client.post("/api/v1/auth/mfa/verify", json={"code": totp.now()})
    assert response.json() == {"mfa_passed": True}
    return totp


def test_staff_without_mfa_reach_only_the_setup(admin: TestClient) -> None:
    for path in ("/auth/me", "/users/me"):
        expect(admin.get(f"/api/v1{path}"), 403, "mfa_required")
    old = admin.cookies[COOKIE]
    uri = admin.post("/api/v1/auth/mfa/setup").json()["otpauth_uri"]
    assert uri.startswith("otpauth://totp/KWELI:")
    turn_on_mfa(admin)
    assert admin.cookies[COOKIE] != old
    assert admin.get("/api/v1/auth/me").json()["user"]["roles"] == ["admin", "buyer"]


def test_the_next_login_needs_a_code_and_cannot_skip_it(admin: TestClient, clock: Clock) -> None:
    totp = turn_on_mfa(admin)
    log_in(admin)
    expect(admin.get("/api/v1/auth/me"), 403, "mfa_required")
    expect(admin.post("/api/v1/auth/mfa/setup"), 409, "mfa_already_enabled")

    same_code = admin.post("/api/v1/auth/mfa/verify", json={"code": totp.now()})
    expect(same_code, 400, "invalid_code")  # each code works once
    clock(timedelta(minutes=2))
    code = totp.at(datetime.now(UTC) + timedelta(minutes=2))
    assert admin.post("/api/v1/auth/mfa/verify", json={"code": code}).status_code == 200
    assert admin.get("/api/v1/auth/me").status_code == 200


def test_mfa_guesses_are_limited(admin: TestClient) -> None:
    totp = pyotp.TOTP(admin.post("/api/v1/auth/mfa/setup").json()["secret"])
    wrong = "000000" if totp.now() != "000000" else "111111"
    for _ in range(5):
        expect(admin.post("/api/v1/auth/mfa/verify", json={"code": wrong}), 400, "invalid_code")
    expect(admin.post("/api/v1/auth/mfa/verify", json={"code": totp.now()}), 429, "rate_limited")


def test_staff_sessions_end_after_30_idle_minutes_or_12_hours(admin: TestClient, clock: Clock) -> None:
    turn_on_mfa(admin)
    for _ in range(24):
        clock(timedelta(minutes=29))
        assert admin.get("/api/v1/auth/me").status_code == 200
    clock(timedelta(minutes=29))
    expect(admin.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_a_new_staff_role_applies_to_the_open_session(
    member: TestClient, connection: Connection, clock: Clock
) -> None:
    connection.execute(text("INSERT INTO user_roles (user_id, role) SELECT id, 'finance' FROM users"))
    expect(member.get("/api/v1/auth/me"), 403, "mfa_required")
    clock(timedelta(minutes=31))
    expect(member.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_recovering_an_administrator(admin: TestClient, connection: Connection) -> None:
    turn_on_mfa(admin)
    with Session(connection, join_transaction_mode="create_savepoint") as session, session.begin():
        save_admin(session, EMAIL, "Amina K", NEW_PASSWORD)
    expect(admin.get("/api/v1/auth/me"), 401, "not_authenticated")
    log_in(admin, NEW_PASSWORD)
    assert admin.post("/api/v1/auth/mfa/setup").status_code == 200
    actions = connection.scalars(text("SELECT action FROM audit_logs ORDER BY id")).all()
    assert actions == ["admin_created", "admin_recovered"]
