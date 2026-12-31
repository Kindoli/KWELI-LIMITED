"""Work done every few minutes: python -m app.jobs.run_due. Azure will run this on a schedule."""

import logging

from sqlalchemy import text

from app.core.database import get_engine
from app.modules.notifications.service import send_queued


def run() -> None:
    sent = send_queued(limit=500)
    with get_engine().begin() as connection:
        connection.execute(
            text("DELETE FROM rate_limit_counters WHERE window_start < now() - interval '2 days'")
        )
        connection.execute(
            text("DELETE FROM user_sessions WHERE least(expires_at, revoked_at) < now() - interval '30 days'")
        )
        connection.execute(text("DELETE FROM user_tokens WHERE expires_at < now() - interval '30 days'"))
    logging.getLogger("kweli.jobs").info("Handled %d messages and removed old records", sent)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
