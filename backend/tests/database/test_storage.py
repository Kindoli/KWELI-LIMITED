"""Real file storage. Needs Azurite, which Docker Compose starts."""

import os
from collections.abc import Iterator

import httpx2
import pytest
from azure.core.exceptions import AzureError

from app.core import storage

WEBSITE = "http://localhost:3000"


@pytest.fixture(scope="module", autouse=True)
def azurite() -> Iterator[None]:
    storage.prepare_local()
    yield
    for container in ("uploads", "public-images", "private-docs"):
        storage.delete(container, "test/")


def reachable(url: str) -> str:
    """Tests inside Docker reach Azurite by its own name, not by the browser's address."""
    endpoint = os.environ["STORAGE_CONNECTION_STRING"].split("BlobEndpoint=")[1].rstrip(";")
    return url.replace(os.environ["STORAGE_PUBLIC_URL"], endpoint)


def test_a_link_allows_one_upload_and_nothing_else() -> None:
    storage.delete("uploads", "test/one")
    url = reachable(storage.upload_link("test/one")[0])
    headers = {"x-ms-blob-type": "BlockBlob", "Origin": WEBSITE}
    answer = httpx2.put(url, content=b"hello", headers=headers)
    assert answer.status_code == 201, answer.text
    assert answer.headers["Access-Control-Allow-Origin"] == WEBSITE
    assert storage.read("uploads", "test/one", 100) == b"hello"
    assert storage.read("uploads", "test/one", 4) is None  # too large

    assert httpx2.put(url, content=b"changed", headers=headers).status_code == 403
    assert httpx2.get(url).status_code == 403
    assert httpx2.put(url.replace("test/one", "test/two"), content=b"x", headers=headers).status_code == 403


def test_only_photographs_are_public() -> None:
    for container in ("public-images", "private-docs"):
        storage.delete(container, "test/")
        storage.save(container, "test/file", b"data", "image/webp")
    answer = httpx2.get(reachable(storage.public_url("test/file")))
    assert (answer.status_code, answer.content) == (200, b"data")
    assert "immutable" in answer.headers["Cache-Control"]
    assert httpx2.get(reachable(storage.public_url("test/file", "private-docs"))).status_code in (
        403,
        404,
        409,
    )


def test_missing_files() -> None:
    assert storage.read("uploads", "test/nothing", 10) is None
    storage.delete("uploads", "test/nothing")


def test_a_failed_deletion_does_not_stop_the_request(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail() -> None:
        raise AzureError("down")

    monkeypatch.setattr(storage, "_client", fail)
    storage.delete("uploads", "test/")
