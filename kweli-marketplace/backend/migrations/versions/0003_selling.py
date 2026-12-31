"""Remember who wants to sell, and the price that was approved."""

from pathlib import Path

from alembic import op

from app.core.sql import run_sql_file

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

SQL = Path(__file__).parents[1] / "sql"


def upgrade() -> None:
    run_sql_file(op.get_bind(), SQL / "0003_selling.sql")


def downgrade() -> None:
    run_sql_file(op.get_bind(), SQL / "0003_selling_down.sql")
