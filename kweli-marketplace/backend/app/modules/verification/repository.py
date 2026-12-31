"""Database queries for checks."""

import uuid
from collections.abc import Collection, Sequence

from sqlalchemy import Row, Uuid, column, exists, func, select, table, update
from sqlalchemy.orm import Session

from app.modules.verification.models import (
    PartnerOrganisation,
    SellerVerificationRecord,
    VerificationDocument,
    VerificationRecord,
)

# A view: PostgreSQL works out the badges each time, so an expired check disappears at once
badges_view = table(
    "v_property_badges",
    column("property_id", Uuid),
    column("seller_verified"),
    column("documents_reviewed"),
    column("independently_inspected"),
    column("kweli_verified"),
)


def badges(session: Session, property_ids: Collection[uuid.UUID]) -> Sequence[Row]:  # type: ignore[type-arg]
    return session.execute(select(badges_view).where(badges_view.c.property_id.in_(property_ids))).all()


def seller_is_verified(session: Session, seller_id: uuid.UUID) -> bool:
    record = SellerVerificationRecord
    return bool(
        session.scalar(
            select(
                exists().where(
                    record.seller_id == seller_id,
                    record.status == "passed",
                    record.valid_until >= func.current_date(),
                )
            )
        )
    )


def current_checks(session: Session, property_id: uuid.UUID) -> Sequence[Row[VerificationRecord, str | None]]:
    return session.execute(
        select(VerificationRecord, PartnerOrganisation.profession)
        .outerjoin(PartnerOrganisation, PartnerOrganisation.id == VerificationRecord.partner_id)
        .where(
            VerificationRecord.property_id == property_id,
            VerificationRecord.status == "passed",
            VerificationRecord.valid_until >= func.current_date(),
        )
        .order_by(VerificationRecord.performed_at)
    ).all()


def revoke(session: Session, property_id: uuid.UUID, reason: str) -> None:
    session.execute(
        update(VerificationRecord)
        .where(VerificationRecord.property_id == property_id, VerificationRecord.status == "passed")
        .values(status="revoked", revoked_at=func.now(), revoked_reason=reason)
    )


def document_is_evidence(session: Session, document_id: uuid.UUID) -> bool:
    return bool(
        session.scalar(select(exists().where(VerificationDocument.property_document_id == document_id)))
    )
