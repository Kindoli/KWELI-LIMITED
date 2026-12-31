"""Messages are first saved with the event they belong to, then sent. A failure is tried again later."""

import logging
import uuid
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_engine
from app.core.security import decrypt, encrypt
from app.modules.notifications import providers
from app.modules.notifications.models import Notification
from app.modules.notifications.templates import EMAILS, TEXT_MESSAGES

logger = logging.getLogger("kweli.notifications")

RETRY_MINUTES = (1, 5, 30, 120)


def queue_email(
    session: Session, template: str, to: str, *, user_id: uuid.UUID | None = None, secret: str = ""
) -> None:
    _queue(session, "email", template, to, user_id, secret)


def queue_sms(session: Session, template: str, to: str, *, user_id: uuid.UUID, secret: str) -> None:
    _queue(session, "sms", template, to, user_id, secret)


def _queue(
    session: Session, channel: str, template: str, to: str, user_id: uuid.UUID | None, secret: str
) -> None:
    # A link or code is encrypted while it waits, so a copy of the database cannot be used to log in
    payload = {"secret": encrypt(secret).decode()} if secret else {}
    session.add(
        Notification(channel=channel, template=template, recipient=to, user_id=user_id, payload=payload)
    )


def send_queued(limit: int = 20) -> int:
    """Send what is due. Returns how many were handled. Two copies never send the same message."""
    handled = 0
    while handled < limit:
        with Session(get_engine()) as session, session.begin():
            message = session.scalars(
                select(Notification)
                .where(
                    Notification.status == "queued",
                    Notification.channel != "in_app",
                    Notification.next_attempt_at <= func.now(),
                )
                .order_by(Notification.next_attempt_at)
                .limit(1)
                .with_for_update(skip_locked=True)  # another copy skips a message that is being sent
            ).first()
            if message is None:
                break
            _send(message)
        handled += 1
    return handled


def _send(message: Notification) -> None:
    try:
        secret = decrypt(message.payload["secret"].encode()) if "secret" in message.payload else ""
        to = message.recipient or ""
        if message.channel == "email":
            providers.send_email(to, EMAILS[message.template](get_settings().site_url, secret))
        else:
            providers.send_sms(to, TEXT_MESSAGES[message.template](secret))
    except Exception as error:
        # Any fault of one message must not stop the others. Only its type is kept, because the text of
        # an email error can contain the address.
        message.last_error = type(error).__name__
        if message.attempts < len(RETRY_MINUTES):
            message.next_attempt_at = func.now() + timedelta(minutes=RETRY_MINUTES[message.attempts])
        else:
            message.status = "failed"
            message.payload = {}
        message.attempts += 1
        level = logging.ERROR if message.status == "failed" else logging.WARNING
        logger.log(
            level, "Message %s not sent (%s), attempt %d", message.id, message.last_error, message.attempts
        )
    else:
        message.status = "sent"
        message.sent_at = func.now()
        message.attempts += 1
        message.payload = {}  # the link or code is no longer needed
