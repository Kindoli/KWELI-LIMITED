import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.rate_limit import network_of


def test_missing_setting_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL")
    with pytest.raises(ValidationError, match="database_url"):
        Settings()


def test_password_is_not_printed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://kweli:do-not-show@db/kweli")
    assert "do-not-show" not in repr(Settings())


@pytest.mark.parametrize(
    ("name", "value", "problem"),
    [
        ("FIELD_ENCRYPTION_KEY", "change-me-for-local-use-only-not-a-real-key", "example value"),
        ("SITE_URL", "http://example.test", "https://"),
    ],
)
def test_production_refuses_unsafe_settings(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str, problem: str
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SITE_URL", "https://example.test")
    Settings()
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError, match=problem):
        Settings()


@pytest.mark.parametrize(
    ("address", "counted_as"),
    [("192.0.2.7", "192.0.2.7"), ("2001:db8:1:2:3:4:5:6", "2001:db8:1:2::/64")],
)
def test_one_home_connection_counts_once(address: str, counted_as: str) -> None:
    assert network_of(address) == counted_as


def test_a_wrong_setting_does_not_print_the_others(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://kweli:do-not-show@db/kweli")
    monkeypatch.setenv("APP_ENV", "production")  # refused, because SITE_URL is not https
    with pytest.raises(ValidationError) as caught:
        Settings()
    assert "do-not-show" not in str(caught.value)
