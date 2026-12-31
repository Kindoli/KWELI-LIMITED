"""Receiving files. The browser sends them straight to storage, then tells the API the key."""

import uuid
from datetime import timedelta

from app.core import rate_limit, storage
from app.core.errors import AppError
from app.modules.uploads.schemas import Purpose, UploadBody, UploadLink

MAX_BYTES = 15 * 1024 * 1024
ALLOWED: dict[Purpose, tuple[str, ...]] = {
    "property_image": ("image/jpeg", "image/png", "image/webp"),
    "property_document": ("application/pdf", "image/jpeg", "image/png"),
}
SIGNATURES = {b"%PDF-": "application/pdf", b"\xff\xd8\xff": "image/jpeg", b"\x89PNG\r\n\x1a\n": "image/png"}


def invalid_file(message: str) -> AppError:
    return AppError(422, "invalid_file", message)


def create_link(user_id: uuid.UUID, body: UploadBody) -> UploadLink:
    if body.content_type not in ALLOWED[body.purpose]:
        names = [name.split("/")[1].upper() for name in ALLOWED[body.purpose]]
        raise invalid_file(f"Use one of these kinds of file: {', '.join(names)}.")
    if body.size_bytes > MAX_BYTES:
        raise AppError(413, "file_too_large", "This file is larger than 15 MB.")
    rate_limit.limit("upload", str(user_id), 200, timedelta(hours=1))
    key = f"{user_id}/{body.purpose}/{uuid.uuid4()}"
    url, expires_at = storage.upload_link(key)
    return UploadLink(upload_key=key, upload_url=url, expires_at=expires_at)


def receive(user_id: uuid.UUID, purpose: Purpose, key: str) -> bytes:
    """The uploaded file. The key holds its owner and purpose, so nobody can use another person's file."""
    if not key.startswith(f"{user_id}/{purpose}/"):
        raise invalid_file("We could not find this file. Please upload it again.")
    data = storage.read("uploads", key, MAX_BYTES)
    if not data:
        raise invalid_file("This file is missing, empty or larger than 15 MB. Please upload it again.")
    return data


def document_type_of(data: bytes) -> str:
    """The real type, read from the first bytes. A program renamed to .pdf is refused here."""
    for signature, content_type in SIGNATURES.items():
        if data.startswith(signature):
            return content_type
    raise invalid_file("This is not a PDF, JPEG or PNG file.")


def discard(key: str) -> None:
    storage.delete("uploads", key)
