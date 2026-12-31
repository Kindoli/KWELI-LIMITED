"""Rules for checks. Phase 7 adds the work of reviewers and partners."""

import uuid
from collections.abc import Collection

from sqlalchemy.orm import Session

from app.modules.verification import repository
from app.modules.verification.schemas import Badges, PublicCheck


def badges_of(session: Session, property_ids: Collection[uuid.UUID]) -> dict[uuid.UUID, Badges]:
    return {
        row.property_id: Badges.model_validate(row, from_attributes=True)
        for row in repository.badges(session, property_ids)
    }


def seller_is_verified(session: Session, seller_id: uuid.UUID) -> bool:
    return repository.seller_is_verified(session, seller_id)


def list_public_checks(session: Session, property_id: uuid.UUID) -> list[PublicCheck]:
    """Current checks only, in the words written for the public."""
    return [
        PublicCheck.model_validate(
            {
                "type": check.check_type,
                "summary": check.public_summary,
                "performed_by_kind": profession.capitalize() if profession else "KWELI reviewer",
                "performed_on": check.performed_at.date() if check.performed_at else None,
                "valid_until": check.valid_until,
                "limitations": check.limitations,
            }
        )
        for check, profession in repository.current_checks(session, property_id)
    ]


def revoke_property_checks(session: Session, property_id: uuid.UUID, reason: str) -> None:
    """The papers and the visit described something else, so the badges end now."""
    repository.revoke(session, property_id, reason)


def document_is_evidence(session: Session, document_id: uuid.UUID) -> bool:
    return repository.document_is_evidence(session, document_id)
