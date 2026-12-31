"""The permanent record of sensitive actions."""

import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.modules.administration.models import AuditLog


def record(
    session: Session,
    action: str,
    entity_type: str,
    entity_id: object,
    *,
    actor_id: uuid.UUID | None = None,
    actor_role: str | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    reason: str | None = None,
    request_id: str | None = None,
) -> None:
    """Saved in the same transaction as the action. Never pass passwords, codes or document contents."""
    session.add(
        AuditLog(
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            actor_user_id=actor_id,
            actor_role=actor_role,
            before_data=before,
            after_data=after,
            reason=reason,
            request_id=request_id,
        )
    )
