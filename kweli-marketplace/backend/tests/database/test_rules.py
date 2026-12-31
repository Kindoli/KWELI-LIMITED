"""Rules that must hold even if the application code is wrong. They use the invented sample data."""

import pytest
from sqlalchemy import Connection, text
from sqlalchemy.exc import DBAPIError

VILLA = "20000000-0000-4000-8000-000000000002"  # has all four statuses
PLOT = "20000000-0000-4000-8000-000000000001"  # has a verified seller only
DRAFT = "20000000-0000-4000-8000-000000000003"
ADMIN = "00000000-0000-4000-8000-000000000001"
REVIEWER = "00000000-0000-4000-8000-000000000002"

pytestmark = pytest.mark.usefixtures("sample_data")


def badges(connection: Connection, property_id: str) -> dict[str, bool]:
    row = connection.execute(
        text("SELECT * FROM v_property_badges WHERE property_id = :id"), {"id": property_id}
    ).one()
    return {name: value for name, value in row._mapping.items() if name != "property_id"}


def expect_refusal(connection: Connection, sql: str, message: str) -> None:
    with pytest.raises(DBAPIError, match=message), connection.begin_nested():
        connection.execute(text(sql))


def award(property_id: str, approver: str) -> str:
    return f"""
    INSERT INTO verification_records (property_id, check_type, status, requested_by, performed_by,
      performed_at, scope_checked, public_summary, limitations, valid_until)
    VALUES ('{property_id}', 'kweli_verified', 'passed', '{ADMIN}', '{approver}',
      now(), 'All', 'All', 'Not a guarantee', current_date + 900)
    """  # noqa: S608


def test_each_status_is_separate(connection: Connection) -> None:
    assert all(badges(connection, VILLA).values())
    assert badges(connection, PLOT) == {
        "seller_verified": True,
        "documents_reviewed": False,
        "independently_inspected": False,
        "kweli_verified": False,
    }


def test_kweli_verified_needs_all_three_checks(connection: Connection) -> None:
    expect_refusal(connection, award(PLOT, ADMIN), "needs current seller, document and inspection checks")


def test_kweli_verified_needs_a_second_person(connection: Connection) -> None:
    expect_refusal(connection, award(VILLA, REVIEWER), "performed none of the checks")


def test_kweli_verified_is_refused_with_an_open_red_flag(connection: Connection) -> None:
    connection.execute(
        text(
            "INSERT INTO verification_records (property_id, check_type, status, requested_by,"
            " has_open_red_flag) VALUES (:id, 'document_review', 'in_review', :admin, true)"
        ),
        {"id": VILLA, "admin": ADMIN},
    )
    expect_refusal(connection, award(VILLA, ADMIN), "open red flag")


def test_kweli_verified_ends_with_its_first_check(connection: Connection) -> None:
    days = connection.scalar(
        text(
            "SELECT valid_until - current_date FROM verification_records WHERE check_type = 'kweli_verified'"
        )
    )
    assert days == 90  # the document check, although 900 was asked for


@pytest.mark.parametrize(
    "change",
    [
        "valid_until = current_date - 1",
        "status = 'revoked', revoked_reason = 'Test', revoked_at = now()",
    ],
)
def test_an_expired_or_revoked_check_removes_the_status(connection: Connection, change: str) -> None:
    connection.execute(
        text(f"UPDATE verification_records SET {change} WHERE check_type = 'inspection'")  # noqa: S608
    )
    result = badges(connection, VILLA)
    assert not result["independently_inspected"]
    assert not result["kweli_verified"]
    assert result["documents_reviewed"]


@pytest.mark.parametrize(
    "sql",
    ["UPDATE audit_logs SET action = 'x'", "DELETE FROM audit_logs", "TRUNCATE audit_logs"],
)
def test_the_audit_log_cannot_be_changed(connection: Connection, sql: str) -> None:
    connection.execute(
        text("INSERT INTO audit_logs (action, entity_type, entity_id) VALUES ('test', 'property', '1')")
    )
    expect_refusal(connection, sql, "append-only")


def test_status_changes_are_recorded_with_who_and_why(connection: Connection) -> None:
    connection.execute(
        text("SELECT set_config('app.user_id', :id, true), set_config('app.reason', 'Owner asked', true)"),
        {"id": ADMIN},
    )
    connection.execute(text("UPDATE properties SET status = 'paused' WHERE id = :id"), {"id": PLOT})
    row = connection.execute(
        text(
            "SELECT from_status, to_status, reason, changed_by::text FROM property_status_history"
            " WHERE property_id = :id ORDER BY id DESC LIMIT 1"
        ),
        {"id": PLOT},
    ).one()
    assert tuple(row) == ("published", "paused", "Owner asked", ADMIN)


def test_an_unfinished_listing_cannot_be_submitted(connection: Connection) -> None:
    expect_refusal(
        connection,
        f"UPDATE properties SET status = 'submitted' WHERE id = '{DRAFT}'",  # noqa: S608
        "complete_unless_draft",
    )


def test_commission_terms_must_fit_their_type(connection: Connection) -> None:
    expect_refusal(
        connection,
        "UPDATE commission_agreements SET commission_type = 'fixed'",
        "terms_match_type",
    )


def test_a_part_payment_leaves_a_balance(connection: Connection) -> None:
    row = connection.execute(text("SELECT due_amount, paid_amount, balance FROM v_commission_balances")).one()
    assert [int(value) for value in row] == [10_500_000, 4_000_000, 6_500_000]
