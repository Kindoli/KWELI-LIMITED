"""Each request is one transaction: all of it is saved, or none of it."""

import pytest
from sqlalchemy import Engine, text

from app.core.database import get_session

INSERT = text("INSERT INTO rate_limit_counters (bucket, window_start) VALUES ('session-test', now())")
COUNT = text("SELECT count(*) FROM rate_limit_counters WHERE bucket = 'session-test'")
DELETE = text("DELETE FROM rate_limit_counters WHERE bucket = 'session-test'")


def saved_rows(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(COUNT).scalar_one())


def test_success_saves(engine: Engine) -> None:
    request = get_session()
    next(request).execute(INSERT)
    with pytest.raises(StopIteration):
        next(request)
    assert saved_rows(engine) == 1
    with engine.begin() as connection:
        connection.execute(DELETE)


def test_failure_undoes(engine: Engine) -> None:
    request = get_session()
    next(request).execute(INSERT)
    with pytest.raises(RuntimeError):
        request.throw(RuntimeError())  # type: ignore[attr-defined]
    assert saved_rows(engine) == 0
