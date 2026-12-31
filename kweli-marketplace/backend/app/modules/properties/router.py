"""Listing endpoints. Searching comes in Phase 5."""

import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Path, Query, Response

from app.core import storage
from app.core.dependencies import SessionDep, public, require_role
from app.modules.identity.service import CurrentUser
from app.modules.properties import files, service
from app.modules.properties.schemas import (
    DocumentOut,
    ImageOut,
    ImagesBody,
    ListingBody,
    ListingItem,
    NewDocumentBody,
    NewImageBody,
    NewListingBody,
    Page,
    PropertyDetail,
    PropertyPrivate,
    Reference,
    Status,
    StatusBody,
    SubmitBody,
)
from app.modules.uploads import service as uploads

router = APIRouter()
listings = APIRouter(prefix="/properties", tags=["Properties"])
Seller = Annotated[CurrentUser, Depends(require_role("seller"), scope="function")]


@router.get(
    "/reference",
    tags=["Geography and reference"],
    summary="Choices for forms and filters",
    dependencies=[Depends(public)],
)
def get_reference(session: SessionDep, response: Response) -> Reference:
    response.headers["Cache-Control"] = "public, max-age=3600"  # browsers may keep it for one hour
    return service.get_reference(session)


# ---------- Reading ----------


# "mine" stands before "{id_or_slug}", because FastAPI uses the first address that fits
@listings.get("/mine", summary="My sellers' listings, any status")
def list_mine(
    current: Seller,
    session: SessionDep,
    status: Status | None = None,
    page: Annotated[int, Query(ge=1, le=50)] = 1,
) -> Page[ListingItem]:
    return service.list_mine(session, current, status, page)


@listings.get("/{id_or_slug}", summary="Public detail", dependencies=[Depends(public)])
def get_public(
    id_or_slug: Annotated[str, Path(pattern=r"^[a-z0-9-]{1,100}$")], session: SessionDep
) -> PropertyDetail:
    return service.get_public(session, id_or_slug)


@listings.get("/{property_id}/private", summary="Full record for editing")
def get_private(property_id: uuid.UUID, current: Seller, session: SessionDep) -> PropertyPrivate:
    return service.describe(session, service.find_mine(session, current, property_id))


# ---------- Writing ----------


@listings.post("", status_code=201, summary="Create a draft")
def create(body: NewListingBody, current: Seller, session: SessionDep) -> PropertyPrivate:
    return service.create(session, current, body)


@listings.patch("/{property_id}", summary="Change a listing")
def change(
    property_id: uuid.UUID, body: ListingBody, current: Seller, session: SessionDep
) -> PropertyPrivate:
    return service.change(session, current, property_id, body)


@listings.delete("/{property_id}", status_code=204, summary="Delete a draft")
def delete_draft(
    property_id: uuid.UUID, current: Seller, session: SessionDep, background: BackgroundTasks
) -> None:
    # Files are deleted after the answer, when the change in the database is certain
    for prefix in service.delete_draft(session, current, property_id):
        background.add_task(storage.delete, "public-images", prefix)
        background.add_task(storage.delete, "private-docs", prefix)


@listings.post("/{property_id}/submit", summary="Send for review")
def submit(property_id: uuid.UUID, body: SubmitBody, current: Seller, session: SessionDep) -> PropertyPrivate:
    return service.submit(session, current, property_id)


@listings.patch("/{property_id}/status", summary="Pause, resume, under offer, sold, withdraw or renew")
def change_status(
    property_id: uuid.UUID, body: StatusBody, current: Seller, session: SessionDep
) -> PropertyPrivate:
    return service.change_status(session, current, property_id, body)


# ---------- Files ----------


@listings.post("/{property_id}/images", status_code=201, summary="Attach an uploaded photograph")
def add_image(
    property_id: uuid.UUID,
    body: NewImageBody,
    current: Seller,
    session: SessionDep,
    background: BackgroundTasks,
) -> ImageOut:
    image = files.add_image(session, current, property_id, body)
    background.add_task(uploads.discard, body.upload_key)
    return image


@listings.patch("/{property_id}/images", summary="Order photographs, set the cover and texts")
def arrange_images(
    property_id: uuid.UUID, body: ImagesBody, current: Seller, session: SessionDep
) -> list[ImageOut]:
    return files.arrange_images(session, current, property_id, body)


@listings.delete("/{property_id}/images/{image_id}", status_code=204, summary="Remove a photograph")
def remove_image(
    property_id: uuid.UUID,
    image_id: uuid.UUID,
    current: Seller,
    session: SessionDep,
    background: BackgroundTasks,
) -> None:
    key = files.remove_image(session, current, property_id, image_id)
    background.add_task(storage.delete, "public-images", key)


@listings.post("/{property_id}/documents", status_code=201, summary="Attach a private document")
def add_document(
    property_id: uuid.UUID,
    body: NewDocumentBody,
    current: Seller,
    session: SessionDep,
    background: BackgroundTasks,
) -> DocumentOut:
    document = files.add_document(session, current, property_id, body)
    background.add_task(uploads.discard, body.upload_key)
    return document


@listings.delete("/{property_id}/documents/{document_id}", status_code=204, summary="Remove a document")
def remove_document(
    property_id: uuid.UUID,
    document_id: uuid.UUID,
    current: Seller,
    session: SessionDep,
    background: BackgroundTasks,
) -> None:
    key = files.remove_document(session, current, property_id, document_id)
    background.add_task(storage.delete, "private-docs", key)
