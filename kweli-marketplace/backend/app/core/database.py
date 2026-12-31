"""The connection to PostgreSQL."""

import uuid
from collections.abc import Iterator
from datetime import datetime
from functools import lru_cache
from typing import Annotated, Any

from sqlalchemy import DateTime, Engine, FetchedValue, MetaData, Text, create_engine, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Session, mapped_column

from app.core.config import get_settings
from app.core.errors import AppError


class Base(DeclarativeBase):
    """Every table class inherits from this, which is how Alembic finds them all.

    Models describe columns, keys and indexes. The remaining rules (CHECK, triggers and views) live only
    in the migrations, because Alembic cannot compare them.
    """

    # Python type on the left, PostgreSQL type on the right
    type_annotation_map = {str: Text, datetime: DateTime(timezone=True), dict[str, Any]: JSONB}

    # The names PostgreSQL itself gives, so models and database agree
    metadata = MetaData(
        naming_convention={
            "pk": "%(table_name)s_pkey",
            "uq": "%(table_name)s_%(column_0_N_name)s_key",
            "fk": "%(table_name)s_%(column_0_name)s_fkey",
        }
    )


# Columns that many tables share. PostgreSQL fills them in.
UuidKey = Annotated[uuid.UUID, mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))]
CreatedAt = Annotated[datetime, mapped_column(server_default=func.now())]
UpdatedAt = Annotated[datetime, mapped_column(server_default=func.now(), server_onupdate=FetchedValue())]


@lru_cache
def get_engine() -> Engine:
    """One pool of connections, shared by the whole API and opened on first use."""
    return create_engine(
        get_settings().database_url.get_secret_value(),
        pool_pre_ping=True,  # replaces a connection that the database has closed
        connect_args={"connect_timeout": 5},
    )


def one_transaction(session: Session) -> Iterator[Session]:
    """Everything a request does is saved together if it succeeds, and undone if it fails."""
    try:
        yield session
    except AppError as error:
        if error.keep_changes:
            session.commit()
        else:
            session.rollback()
        raise
    except BaseException:
        session.rollback()
        raise
    session.commit()


def act_as(session: Session, user_id: uuid.UUID, reason: str | None = None) -> None:
    """Tells the status history who is making the next change, and why. Forgotten when the request ends."""
    session.flush()  # earlier changes belong to the earlier reason
    session.execute(
        text("SELECT set_config('app.user_id', :user_id, true), set_config('app.reason', :reason, true)"),
        {"user_id": str(user_id), "reason": reason or ""},
    )


def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield from one_transaction(session)
