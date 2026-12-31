"""Create the 49 tables, with their keys and rules."""

from pathlib import Path

from alembic import op

from app.core.sql import run_sql_file

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

SQL = Path(__file__).parents[1] / "sql"


def upgrade() -> None:
    run_sql_file(op.get_bind(), SQL / "0001_tables.sql")


def downgrade() -> None:
    """Removes every table and all data in them."""
    run_sql_file(op.get_bind(), SQL / "0001_tables_down.sql")
