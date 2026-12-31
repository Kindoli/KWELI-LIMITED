"""Messages are sent once, tried again after a failure, and never keep a link or code afterwards."""

import logging
from collections.abc import Iterator
from email.message import EmailMessage

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.jobs import run_due
from app.modules.notifications import providers
from app.modules.notifications.service import queue_email, send_queued
from app.modules.notifications.templates import EMAILS


@pytest.fixture
def outbox(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> Iterator[list[EmailMessage]]:
    """Catches emails instead of sending them."""
    sent: list[EmailMessage] = []

    class FakeServer:
        def __init__(self, *_: object, **__: object) -> None: ...
        def __enter__(self) -> "FakeServer":
            return self

        def __exit__(self, *_: object) -> None: ...
        def send_message(self, message: EmailMessage) -> None:
            sent.append(message)

    monkeypatch.setattr("smtplib.SMTP", FakeServer)
    yield sent
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM notifications"))


def queue(engine: Engine) -> None:
    with Session(engine) as session, session.begin():
        queue_email(session, "reset_password", "amina@example.com", secret="the-secret-link")


def state(engine: Engine) -> tuple[object, ...]:
    with engine.connect() as connection:
        row = connection.execute(
            text(
                "SELECT status, attempts, payload, last_error,"
                " round(extract(epoch FROM next_attempt_at - now()) / 60) FROM notifications"
            )
        ).one()
        return tuple(row)


def test_an_email_is_sent_once(engine: Engine, outbox: list[EmailMessage]) -> None:
    queue(engine)
    assert send_queued() == 1
    assert send_queued() == 0
    [message] = outbox
    assert message["To"] == "amina@example.com"
    plain = message.get_body(("plain",))
    assert plain
    assert "http://localhost:3000/reset-password#token=the-secret-link" in plain.get_content()
    assert state(engine)[:4] == ("sent", 1, {}, None)


def test_a_failure_is_tried_again_then_given_up(
    engine: Engine,
    outbox: list[EmailMessage],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def fail(*_: object) -> None:
        raise OSError("amina@example.com refused")

    monkeypatch.setattr(providers, "send_email", fail)
    queue(engine)
    for attempt, minutes in enumerate((1, 5, 30, 120), start=1):
        assert send_queued() == 1
        status, attempts, payload, error, wait = state(engine)
        assert (status, attempts, error, wait) == ("queued", attempt, "OSError", minutes)
        assert payload
        assert "the-secret-link" not in str(payload)
        assert send_queued() == 0  # not due yet
        with engine.begin() as connection:
            connection.execute(text("UPDATE notifications SET next_attempt_at = now()"))
    send_queued()
    assert state(engine)[:3] == ("failed", 5, {})
    assert caplog.records[-1].levelno == logging.ERROR
    assert "amina" not in caplog.text


def test_the_scheduled_job_sends_and_tidies(engine: Engine, outbox: list[EmailMessage]) -> None:
    queue(engine)
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO rate_limit_counters VALUES ('old', now() - interval '3 days', 1)")
        )
    run_due.run()
    assert len(outbox) == 1
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM rate_limit_counters WHERE bucket = 'old'")) == 0


@pytest.mark.parametrize("template", EMAILS)
def test_every_email_can_be_built(template: str) -> None:
    message = providers.build_email("a@example.com", EMAILS[template]("https://site.example", "a&b"))
    assert message["Subject"]
    html = message.get_body(("html",))
    assert html
    assert "https://site.example" in html.get_content()


def test_no_text_messages_without_a_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    class Production:
        is_local = False

    monkeypatch.setattr(providers, "get_settings", Production)
    with pytest.raises(RuntimeError, match="No SMS provider"):
        providers.send_sms("+256700000000", "123456")
