import logging
import re

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def test_unknown_address(client: TestClient) -> None:
    response = client.get("/api/v1/nothing-here")
    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert re.fullmatch(r"req_[0-9a-f]{16}", error["request_id"])
    assert response.headers["X-Request-ID"] == error["request_id"]


def test_wrong_method(client: TestClient) -> None:
    response = client.post("/api/v1/health")
    assert response.status_code == 405
    assert "GET" in response.headers["Allow"]
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_a_crash_shows_no_detail_but_is_logged(caplog: pytest.LogCaptureFixture) -> None:
    router = APIRouter()

    @router.get("/crash")
    def crash() -> None:
        raise RuntimeError("secret detail")

    app = create_app(get_settings())
    app.include_router(router)
    with TestClient(app) as client:
        response = client.get("/crash?email=someone@example.test")
    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (500, "internal_error")
    assert "secret detail" not in response.text
    assert "secret detail" in caplog.text
    assert error["request_id"] in caplog.text


def test_the_request_log_leaves_out_the_query(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger="kweli.request"):
        client.get("/api/v1/health?email=someone@example.test")
    messages = [record.getMessage() for record in caplog.records if record.name == "kweli.request"]
    assert re.fullmatch(r"req_\w+ GET /api/v1/health 200 \d+ms", messages[0])
