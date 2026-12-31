import os
import subprocess
import sys
from typing import get_args

import pytest
from sqlalchemy import Connection, text

from app.core.sql import run_sql_file
from app.modules.properties.schemas import Condition, DocumentType, LandUnit, Status, Tenure
from app.modules.sellers.schemas import SellerCategory
from app.seeds import uganda


def test_uganda_data_is_complete(connection: Connection) -> None:
    def count(table: str) -> int:
        return int(connection.execute(text(f"SELECT count(*) FROM {table}")).scalar_one())  # noqa: S608

    assert count("districts") == 136
    assert count("regions") == 4
    assert count("locations WHERE is_popular") == 13
    assert connection.scalars(text("SELECT code FROM countries WHERE is_active")).all() == ["UG"]


def test_loading_again_keeps_changes_made_by_staff(connection: Connection) -> None:
    connection.execute(text("UPDATE platform_settings SET value = '45' WHERE key = 'listing_valid_days'"))
    before = connection.scalar(text("SELECT count(*) FROM locations"))
    run_sql_file(connection, uganda.SQL)
    assert connection.scalar(text("SELECT count(*) FROM locations")) == before
    value = connection.scalar(text("SELECT value FROM platform_settings WHERE key = 'listing_valid_days'"))
    assert value == 45


@pytest.mark.parametrize(
    ("column", "choices"),
    [
        ("properties_tenure", Tenure),
        ("properties_land_size_unit", LandUnit),
        ("properties_condition", Condition),
        ("properties_status", Status),
        ("property_documents_document_type", DocumentType),
        ("seller_profiles_category", SellerCategory),
    ],
)
def test_choices_in_code_match_the_database(connection: Connection, column: str, choices: object) -> None:
    rule = connection.scalar(
        text("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = :name"),
        {"name": f"{column}_check"},
    )
    assert rule
    assert set(rule.split("'")[1::2]) == set(get_args(choices))


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_sample_data_is_refused_outside_development(environment: str) -> None:
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "app.seeds.sample"],
        env={**os.environ, "APP_ENV": environment, "SITE_URL": "https://example.test"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "Refused" in result.stderr
