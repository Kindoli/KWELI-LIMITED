"""Shared test set-up. Runs before the application is imported.

Tests use real PostgreSQL, on the same server as development but in their own database, whose name ends
in _test. It is deleted and rebuilt at the start of each run. Your development data is never touched.
"""

import os

os.environ["APP_ENV"] = "test"
os.environ["SITE_URL"] = "http://localhost:3000"
os.environ["FIELD_ENCRYPTION_KEY"] = "only-for-tests-only-for-tests-only-for-tests"
os.environ["SMTP_HOST"] = "127.0.0.1"
os.environ["SMTP_PORT"] = "1"  # nothing listens here, so tests can never send a real message
os.environ.setdefault("STORAGE_PUBLIC_URL", "http://127.0.0.1:10000/devstoreaccount1")
_server, _, _name = os.environ["DATABASE_URL"].rpartition("/")
os.environ["DATABASE_URL"] = f"{_server}/{_name.removesuffix('_test')}_test"

from collections.abc import Callable, Iterator  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import Connection, Engine, create_engine, make_url, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core import storage  # noqa: E402
from app.core.database import get_engine, get_session, one_transaction  # noqa: E402
from app.core.sql import run_sql_file  # noqa: E402
from app.main import app  # noqa: E402
from app.seeds import sample, uganda  # noqa: E402

WEBSITE = {"Origin": "http://localhost:3000", "X-KWELI-Request": "1", "X-KWELI-Client-IP": "192.0.2.1"}
TEST_URL = make_url(os.environ["DATABASE_URL"])


def recreate_database(name: str) -> None:
    if not name.endswith("_test"):
        raise ValueError("Tests may only delete databases whose name ends in _test")
    admin = create_engine(TEST_URL.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    admin.dispose()


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    return Config(Path(__file__).parents[1] / "alembic.ini")


@pytest.fixture(scope="session")
def engine(alembic_config: Config) -> Engine:
    """The test database, with every migration and the reference data."""
    assert TEST_URL.database
    recreate_database(TEST_URL.database)
    command.upgrade(alembic_config, "head")
    with get_engine().begin() as connection:
        run_sql_file(connection, uganda.SQL)
    return get_engine()


@pytest.fixture
def connection(engine: Engine) -> Iterator[Connection]:
    """A transaction that is undone after the test, so tests cannot affect each other."""
    with engine.connect() as connection, connection.begin() as transaction:
        yield connection
        transaction.rollback()


@pytest.fixture
def sample_data(connection: Connection) -> None:
    run_sql_file(connection, sample.SQL)


@pytest.fixture
def files(monkeypatch: pytest.MonkeyPatch) -> dict[tuple[str, str], bytes]:
    """Stands in for file storage: (container, name) and content. test_storage.py uses the real one."""
    stored: dict[tuple[str, str], bytes] = {}

    def delete(container: str, prefix: str) -> None:
        for name in [name for name in stored if name[0] == container and name[1].startswith(prefix)]:
            del stored[name]

    def save(container: str, key: str, data: bytes, _: str) -> None:
        stored[container, key] = data

    monkeypatch.setattr(storage, "read", lambda container, key, _: stored.get((container, key)))
    monkeypatch.setattr(storage, "save", save)
    monkeypatch.setattr(storage, "delete", delete)
    return stored


@pytest.fixture
def client(connection: Connection) -> Iterator[TestClient]:
    """Calls the API, which sees the same unfinished transaction as the test."""

    def session_for_test() -> Iterator[Session]:
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield from one_transaction(session)

    # Attempts are counted outside the test's transaction, as in real life. Start each test at zero.
    with get_engine().begin() as counters:
        counters.execute(text("DELETE FROM rate_limit_counters"))
    app.dependency_overrides[get_session] = session_for_test
    with TestClient(app, headers=WEBSITE) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def new_database(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[str], Engine]]:
    """Creates extra empty databases for tests that build or remove tables."""
    engines: list[Engine] = []

    def create(name: str) -> Engine:
        recreate_database(name)
        engines.append(create_engine(TEST_URL.set(database=name)))
        return engines[-1]

    yield create
    for engine in engines:
        engine.dispose()
        recreate_database(str(engine.url.database))
