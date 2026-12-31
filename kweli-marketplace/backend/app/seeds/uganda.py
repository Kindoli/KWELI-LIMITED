"""Load the reference data: python -m app.seeds.uganda. Safe to run in every environment, more than once."""

from pathlib import Path

from app.core.database import get_engine
from app.core.sql import run_sql_file

SQL = Path(__file__).with_name("uganda.sql")

if __name__ == "__main__":
    with get_engine().begin() as connection:
        run_sql_file(connection, SQL)
    print("Uganda reference data is loaded.")
