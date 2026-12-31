"""Runs a file of SQL statements."""

from pathlib import Path

from sqlalchemy import Connection


def run_sql_file(connection: Connection, path: Path) -> None:
    """Run inside the connection's current transaction, so either every statement applies or none does.

    Only for files that are part of this project. Never build the SQL from anything a user typed.
    """
    driver = connection.connection.driver_connection
    if driver is None:
        raise RuntimeError("The database connection is closed")
    driver.execute(path.read_text(encoding="utf-8"))
