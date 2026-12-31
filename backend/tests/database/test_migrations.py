"""The migrations work in both directions, and the models describe the same database."""

from collections.abc import Callable

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, text

import app.models  # noqa: F401
from app.core.config import get_settings
from app.core.database import Base

COLUMNS = """
SELECT c.relname, a.attname, format_type(a.atttypid, a.atttypmod), a.attnotnull, a.attidentity,
       a.attgenerated, pg_get_expr(d.adbin, d.adrelid)
FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid
LEFT JOIN pg_attrdef d ON d.adrelid = c.oid AND d.adnum = a.attnum
WHERE c.relkind = 'r' AND c.relnamespace = 'public'::regnamespace AND a.attnum > 0
  AND c.relname <> 'alembic_version'
"""
INDEXES = """
SELECT indexname, indexdef, '', false, '', '', '' FROM pg_indexes
WHERE schemaname = 'public' AND tablename <> 'alembic_version'
"""
KEYS = """
SELECT conname, conrelid::regclass::text, pg_get_constraintdef(oid), false, '', '', '' FROM pg_constraint
WHERE connamespace = 'public'::regnamespace AND contype IN ('p', 'u', 'f')
  AND conrelid IS DISTINCT FROM to_regclass('alembic_version')
"""


def describe(engine: Engine) -> set[tuple[object, ...]]:
    with engine.connect() as connection:
        return {tuple(row) for sql in (COLUMNS, INDEXES, KEYS) for row in connection.execute(text(sql))}


def test_models_match_the_migrations(engine: Engine, new_database: Callable[[str], Engine]) -> None:
    """Stricter than `alembic check`: also compares default values, index rules and delete rules."""
    from_models = new_database("kweli_models_test")
    with from_models.begin() as connection:
        connection.execute(text("CREATE EXTENSION citext; CREATE EXTENSION pg_trgm"))
        for name in ("property", "enquiry", "transaction"):
            connection.execute(text(f"CREATE SEQUENCE {name}_ref_seq"))
        Base.metadata.create_all(connection)
    assert describe(from_models) == describe(engine)


def test_migrations_can_be_undone_and_repeated(
    alembic_config: Config, new_database: Callable[[str], Engine], monkeypatch: pytest.MonkeyPatch
) -> None:
    scratch = new_database("kweli_migrations_test")
    url = scratch.url.render_as_string(hide_password=False)
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()
    try:
        command.upgrade(alembic_config, "head")
        assert len({row[0] for row in describe(scratch)}) > 49
        command.downgrade(alembic_config, "base")
        assert describe(scratch) == set()
        command.upgrade(alembic_config, "head")
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()


def test_every_updated_at_column_has_its_trigger(engine: Engine) -> None:
    """A new table with updated_at needs its own trigger. This test is the reminder."""
    sql = """
    SELECT table_name FROM information_schema.columns c
    WHERE table_schema = 'public' AND column_name = 'updated_at' AND table_name <> 'platform_settings'
      AND NOT EXISTS (SELECT 1 FROM pg_trigger
                      WHERE tgrelid = c.table_name::regclass AND tgname = 'trg_updated_at')
    """
    with engine.connect() as connection:
        assert connection.execute(text(sql)).all() == []
