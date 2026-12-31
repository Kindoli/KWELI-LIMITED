"""Photographs and private documents of a listing."""

import hashlib
import uuid

from sqlalchemy.orm import Session

from app.core import storage
from app.core.errors import AppError, FieldError, NotFoundError
from app.core.photos import PhotoError, process_photo
from app.modules.administration.service import get_platform_settings
from app.modules.identity.service import CurrentUser
from app.modules.properties import repository, rules
from app.modules.properties.models import PropertyDocument, PropertyImage
from app.modules.properties.schemas import DocumentOut, ImageOut, ImagesBody, NewDocumentBody, NewImageBody
from app.modules.properties.service import describe_image, find_mine, require_editable
from app.modules.uploads import service as uploads
from app.modules.verification.service import document_is_evidence

MAX_DOCUMENTS = 30


def add_image(session: Session, current: CurrentUser, property_id: uuid.UUID, body: NewImageBody) -> ImageOut:
    require_editable(find_mine(session, current, property_id))
    data = uploads.receive(current.user.id, "property_image", body.upload_key)
    try:
        photo = process_photo(data)
    except PhotoError as problem:
        raise uploads.invalid_file(str(problem)) from None

    # Lock only now, so slow picture work does not hold up other changes to the listing
    require_editable(find_mine(session, current, property_id, lock=True))
    images = repository.images_of(session, property_id)
    maximum = get_platform_settings(session, "max_listing_images")["max_listing_images"]
    if len(images) >= maximum:
        raise AppError(409, "image_limit", f"A listing can have at most {maximum} photographs.")
    key = f"properties/{property_id}/{uuid.uuid4()}"
    for width, content in photo.sizes.items():
        storage.save("public-images", f"{key}-{width}.webp", content, "image/webp")
    image = PropertyImage(
        property_id=property_id,
        blob_key=key,
        alt_text=body.alt_text,
        width=photo.width,
        height=photo.height,
        sort_order=max((row.sort_order for row in images), default=-1) + 1,
        is_cover=not images,  # the first one is the cover until the seller chooses another
        processing_status="ready",
        uploaded_by=current.user.id,
    )
    session.add(image)
    session.flush()
    return describe_image(image)


def arrange_images(
    session: Session, current: CurrentUser, property_id: uuid.UUID, body: ImagesBody
) -> list[ImageOut]:
    require_editable(find_mine(session, current, property_id, lock=True))
    images = {row.id: row for row in repository.images_of(session, property_id)}
    if len(body.images) != len(images) or {change.id for change in body.images} != images.keys():
        raise FieldError("images", "The photographs have changed. Reload the page and try again.")
    repository.clear_cover(session, property_id)
    for change in body.images:
        image = images[change.id]
        image.sort_order, image.alt_text, image.is_cover = change.sort_order, change.alt_text, change.is_cover
    session.flush()
    return [describe_image(row) for row in repository.images_of(session, property_id)]


def remove_image(session: Session, current: CurrentUser, property_id: uuid.UUID, image_id: uuid.UUID) -> str:
    """Returns the name of the files, to delete once the change is saved."""
    listing = find_mine(session, current, property_id, lock=True)
    require_editable(listing)
    images = repository.images_of(session, property_id)
    image = next((row for row in images if row.id == image_id), None)
    if image is None:
        raise NotFoundError
    minimum = get_platform_settings(session, "min_listing_images")["min_listing_images"]
    if listing.status in rules.APPROVED and len(images) <= minimum:
        raise AppError(
            409, "image_minimum", f"This listing needs at least {minimum} photographs. Add another one first."
        )
    session.delete(image)
    session.flush()
    if image.is_cover and (rest := [row for row in images if row.id != image_id]):
        rest[0].is_cover = True
    return image.blob_key


def add_document(
    session: Session, current: CurrentUser, property_id: uuid.UUID, body: NewDocumentBody
) -> DocumentOut:
    require_editable(find_mine(session, current, property_id, lock=True))
    if len(repository.documents_of(session, property_id)) >= MAX_DOCUMENTS:
        raise AppError(409, "document_limit", f"A listing can have at most {MAX_DOCUMENTS} documents.")
    data = uploads.receive(current.user.id, "property_document", body.upload_key)
    content_type = uploads.document_type_of(data)
    key = f"properties/{property_id}/{uuid.uuid4()}"
    storage.save("private-docs", key, data, content_type)
    document = PropertyDocument(
        property_id=property_id,
        document_type=body.document_type,
        blob_key=key,
        # Kept only to show it back to people. It is never used as a path.
        original_filename="".join(c for c in body.filename if c.isprintable()) or "document",
        content_type=content_type,
        size_bytes=len(data),
        sha256=hashlib.sha256(data).digest(),
        uploaded_by=current.user.id,
    )
    session.add(document)
    session.flush()
    session.refresh(document)
    return DocumentOut.model_validate(document, from_attributes=True)


def remove_document(
    session: Session, current: CurrentUser, property_id: uuid.UUID, document_id: uuid.UUID
) -> str:
    require_editable(find_mine(session, current, property_id, lock=True))
    document = session.get(PropertyDocument, document_id)
    if document is None or document.property_id != property_id:
        raise NotFoundError
    if document_is_evidence(session, document_id):
        raise AppError(409, "document_in_use", "A check relies on this document, so it cannot be removed.")
    session.delete(document)
    return document.blob_key
