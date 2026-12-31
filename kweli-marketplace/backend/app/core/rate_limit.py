"""Counts attempts in PostgreSQL, so limits hold even when several copies of the API run."""

from datetime import timedelta
from ipaddress import ip_address, ip_network

from sqlalchemy import text

from app.core.database import get_engine
from app.core.errors import AppError
from app.core.security import keyed_hash

_COUNT = text("""
INSERT INTO rate_limit_counters (bucket, window_start)
VALUES (:bucket, date_bin(:window, now(), TIMESTAMPTZ '2000-01-01'))
ON CONFLICT (bucket, window_start) DO UPDATE SET hits = rate_limit_counters.hits + 1
RETURNING hits, extract(epoch FROM window_start + :window - now())::int
""")


def _bucket(name: str, subject: str) -> str:
    """Addresses, emails and phone numbers are stored only as fingerprints."""
    return f"{name}:{keyed_hash(subject.lower()).hex()}"


def limit(name: str, subject: str, maximum: int, window: timedelta) -> None:
    """Count one attempt and refuse it if there have been too many.

    This is saved at once in its own transaction, so a request that fails is still counted.
    """
    with get_engine().begin() as connection:
        hits, seconds_left = connection.execute(
            _COUNT, {"bucket": _bucket(name, subject), "window": window}
        ).one()
    if hits > maximum:
        raise AppError(
            429,
            "rate_limited",
            "Too many attempts. Please wait and try again.",
            headers={"Retry-After": str(max(seconds_left, 1))},
        )


def clear(name: str, subject: str) -> None:
    """Forget earlier attempts after a success."""
    with get_engine().begin() as connection:
        connection.execute(
            text("DELETE FROM rate_limit_counters WHERE bucket = :bucket"),
            {"bucket": _bucket(name, subject)},
        )


def network_of(address: str) -> str:
    """One IPv6 customer has a huge range of addresses, so count the range as one."""
    ip = ip_address(address)
    return str(ip_network(f"{ip}/64", strict=False)) if ip.version == 6 else str(ip)
