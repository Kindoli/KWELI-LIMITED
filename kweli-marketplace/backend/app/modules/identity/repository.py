"""Database queries for people, logins and tokens."""

import uuid
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.modules.identity.models import User, UserRole, UserSession, UserToken


def user_by_email(session: Session, email: str) -> User | None:
    return session.scalars(select(User).where(User.email == email)).one_or_none()


def roles_of(session: Session, user_id: uuid.UUID) -> list[str]:
    return list(
        session.scalars(select(UserRole.role).where(UserRole.user_id == user_id).order_by(UserRole.role))
    )


def session_by_hash(session: Session, token_hash: bytes) -> tuple[UserSession, User] | None:
    row = session.execute(
        select(UserSession, User)
        .join(User, User.id == UserSession.user_id)
        .where(UserSession.token_hash == token_hash, UserSession.revoked_at.is_(None))
    ).one_or_none()
    return (row[0], row[1]) if row else None


def end_sessions(session: Session, user_id: uuid.UUID, keep: uuid.UUID | None = None) -> None:
    statement = update(UserSession).where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
    if keep:
        statement = statement.where(UserSession.id != keep)
    session.execute(statement.values(revoked_at=func.now()))


def cancel_tokens(session: Session, user_id: uuid.UUID, purpose: str) -> None:
    session.execute(
        update(UserToken)
        .where(UserToken.user_id == user_id, UserToken.purpose == purpose, UserToken.used_at.is_(None))
        .values(used_at=func.now())
    )


def use_token(session: Session, token_hash: bytes, purpose: str, now: datetime) -> User | None:
    """Mark a link as used and return its owner. One statement, so two requests cannot both succeed."""
    user_id = session.scalar(
        update(UserToken)
        .where(
            UserToken.token_hash == token_hash,
            UserToken.purpose == purpose,
            UserToken.used_at.is_(None),
            UserToken.expires_at > now,
        )
        .values(used_at=now)
        .returning(UserToken.user_id)
    )
    return session.get(User, user_id) if user_id else None


def current_code(session: Session, user_id: uuid.UUID, now: datetime) -> UserToken | None:
    """The phone code in use. The row is locked, so guesses made at the same moment are counted one by one."""
    return session.scalars(
        select(UserToken)
        .where(
            UserToken.user_id == user_id,
            UserToken.purpose == "verify_phone",
            UserToken.used_at.is_(None),
            UserToken.expires_at > now,
        )
        .with_for_update()
    ).one_or_none()
