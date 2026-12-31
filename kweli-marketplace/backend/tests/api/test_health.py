import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine

from app.core import health
from app.core.config import get_settings
from app.main import create_app


def test_health_says_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_docs_are_hidden_in_production() -> None:
    settings = get_settings().model_copy(update={"app_env": "production"})
    with TestClient(create_app(settings)) as client:
        assert client.get("/docs").status_code == 404
        assert client.get("/openapi.json").status_code == 404
        assert client.get("/api/v1/health").status_code == 200


def test_ready_when_the_database_answers(engine: Engine, client: TestClient) -> None:
    assert client.get("/api/v1/health/ready").json() == {"status": "ok", "database": "ok"}


def test_not_ready_when_the_database_is_down(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    broken = create_engine("postgresql+psycopg://nobody:hidden@127.0.0.1:1/none")
    monkeypatch.setattr(health, "get_engine", lambda: broken)
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"
    assert "hidden" not in response.text
