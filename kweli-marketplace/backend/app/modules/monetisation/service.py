"""Rules for paid promotion. Phase 9 adds agreements, commission and payments."""

import uuid

from sqlalchemy.orm import Session

from app.modules.monetisation import repository


def featured_ids(session: Session) -> set[uuid.UUID]:
    return set(repository.list_featured_ids(session))


def is_featured(session: Session, property_id: uuid.UUID) -> bool:
    return property_id in featured_ids(session)
