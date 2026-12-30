"""Creates the KWELI API."""

from typing import Literal

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel

from app.core.config import Settings, get_settings

API_PREFIX = "/api/v1"

health_router = APIRouter(tags=["Health"])


class HealthStatus(BaseModel):
    status: Literal["ok"]


@health_router.get("/health", summary="Is the process alive?")
async def health() -> HealthStatus:
    return HealthStatus(status="ok")


def create_app(settings: Settings) -> FastAPI:
    """Build the application from the given settings, so tests can use their own."""
    app = FastAPI(
        title="KWELI API",
        version="0.1.0",
        docs_url="/docs" if settings.show_api_docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.show_api_docs else None,
    )
    app.include_router(health_router, prefix=API_PREFIX)
    return app


app = create_app(get_settings())
