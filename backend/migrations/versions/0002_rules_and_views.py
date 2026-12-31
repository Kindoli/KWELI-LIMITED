"""Add indexes, triggers, the badge logic and the reporting views."""

from pathlib import Path

from alembic import op

from app.core.sql import run_sql_file

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

SQL = Path(__file__).parents[1] / "sql"


def upgrade() -> None:
    run_sql_file(op.get_bind(), SQL / "0002_rules_and_views.sql")


def downgrade() -> None:
    run_sql_file(op.get_bind(), SQL / "0002_rules_and_views_down.sql")
