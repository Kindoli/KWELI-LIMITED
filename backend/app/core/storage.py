"""Files in Azure Blob Storage. Azurite stands in for it on your computer.

uploads        files just received, reached only through a short-lived link
public-images  finished photographs that anyone may see
private-docs   documents, never public
"""

import logging
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from typing import Literal

from azure.core.exceptions import AzureError, ResourceExistsError, ResourceNotFoundError
from azure.storage.blob import (
    BlobSasPermissions,
    BlobServiceClient,
    ContentSettings,
    CorsRule,
    generate_blob_sas,
)

from app.core.config import get_settings

Container = Literal["uploads", "public-images", "private-docs"]
LINK_LIFETIME = timedelta(minutes=10)


@lru_cache
def _client() -> BlobServiceClient:
    return BlobServiceClient.from_connection_string(
        get_settings().storage_connection_string.get_secret_value(), retry_total=2, connection_timeout=5
    )


def public_url(key: str, container: Container = "public-images") -> str:
    """The address that a browser uses. It differs from the address the API uses inside Docker."""
    return f"{get_settings().storage_public_url}/{container}/{key}"


def upload_link(key: str) -> tuple[str, datetime]:
    """An address that lets the browser create this one file, and nothing else."""
    expires_at = datetime.now(UTC) + LINK_LIFETIME
    client = _client()
    signature = generate_blob_sas(
        account_name=str(client.account_name),
        container_name="uploads",
        blob_name=key,
        account_key=client.credential.account_key,
        permission=BlobSasPermissions(create=True),
        expiry=expires_at,
    )
    return f"{public_url(key, 'uploads')}?{signature}", expires_at


def read(container: Container, key: str, max_bytes: int) -> bytes | None:
    """The file, or None if it is missing or too large. The size is checked before downloading."""
    blob = _client().get_blob_client(container, key)
    try:
        if blob.get_blob_properties().size > max_bytes:
            return None
        return blob.download_blob().readall()
    except ResourceNotFoundError:
        return None


def save(container: Container, key: str, data: bytes, content_type: str) -> None:
    cache = "public, max-age=31536000, immutable" if container == "public-images" else "no-store"
    _client().get_blob_client(container, key).upload_blob(
        data, content_settings=ContentSettings(content_type=content_type, cache_control=cache)
    )


def delete(container: Container, prefix: str) -> None:
    """Remove every file whose name starts with this. A failure is logged and does not disturb the user."""
    try:
        bucket = _client().get_container_client(container)
        for name in bucket.list_blob_names(name_starts_with=prefix):
            bucket.delete_blob(name)
    except AzureError:
        logging.getLogger("kweli.storage").exception("Could not delete %s/%s", container, prefix)


def prepare_local() -> None:
    """Create the containers in Azurite and let the website upload to them. Azure is set up in Phase 12."""
    client = _client()
    for name in ("uploads", "public-images", "private-docs"):
        try:
            client.create_container(name, public_access="blob" if name == "public-images" else None)
        except ResourceExistsError:
            pass
    rule = CorsRule(
        [get_settings().site_url],
        ["PUT"],
        allowed_headers=["content-type", "x-ms-blob-type"],
        max_age_in_seconds=3600,
    )
    client.set_service_properties(cors=[rule])
