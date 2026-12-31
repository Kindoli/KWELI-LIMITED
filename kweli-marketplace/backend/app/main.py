"""Creates the KWELI API."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from azure.core.exceptions import AzureError
from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

from app.core import health, storage
from app.core.config import Settings, get_settings
from app.core.errors import add_error_handlers
from app.core.middleware import CrossSiteMiddleware, RequestIdMiddleware
from app.modules.geography import router as geography
from app.modules.identity import router as identity
from app.modules.properties import router as properties
from app.modules.search import router as search
from app.modules.sellers import router as sellers
from app.modules.uploads import router as uploads

API_PREFIX = "/api/v1"

# This library otherwise prints every request, with its address
logging.getLogger("azure").setLevel(logging.WARNING)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def prepare(_: FastAPI) -> AsyncIterator[None]:
    """Runs once when the API starts."""
    if get_settings().app_env == "development":
        try:
            await run_in_threadpool(storage.prepare_local)
        except AzureError:
            logging.getLogger("kweli.storage").warning("File storage is not reachable. Uploads will fail.")
    yield


def create_app(settings: Settings) -> FastAPI:
    """Build the application from the given settings, so tests can use their own."""
    app = FastAPI(
        lifespan=prepare,
        title="KWELI API",
        version="0.1.0",
        docs_url="/docs" if settings.show_api_docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.show_api_docs else None,
    )
    # The last one added runs first
    app.add_middleware(CrossSiteMiddleware, site_url=settings.site_url)
    app.add_middleware(RequestIdMiddleware)
    add_error_handlers(app)
    for router in (
        health.router,
        identity.auth,
        identity.users,
        geography.router,
        sellers.router,
        uploads.router,
        properties.router,
        search.router,  # before the listings, whose "{id_or_slug}" would also match "featured"
        properties.listings,
    ):
        app.include_router(router, prefix=API_PREFIX)
    return app


app = create_app(get_settings())
