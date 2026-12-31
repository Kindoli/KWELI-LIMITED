"""Seller endpoints. The public page, documents and team come in Phase 6."""

import uuid

from fastapi import APIRouter

from app.core.dependencies import SessionDep, SignedIn
from app.modules.sellers import service
from app.modules.sellers.schemas import RegisterSellerBody, SellerPrivate

router = APIRouter(prefix="/sellers", tags=["Sellers"])


@router.post("/register", status_code=201, summary="Create a seller profile")
def register(body: RegisterSellerBody, current: SignedIn, session: SessionDep) -> SellerPrivate:
    return service.register(session, current, body)


@router.get("/{seller_id}/private", summary="Full profile, for the seller's own team")
def get_private(seller_id: uuid.UUID, current: SignedIn, session: SessionDep) -> SellerPrivate:
    return service.get_private(session, current.user.id, seller_id)
