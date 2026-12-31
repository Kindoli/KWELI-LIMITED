"""Search endpoints. Everything here is public."""

import uuid
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core import rate_limit
from app.core.dependencies import ClientAddress, SessionDep, public
from app.modules.search import service
from app.modules.search.schemas import PropertyCard, SearchPage, SearchQuery, Sitemap

router = APIRouter(tags=["Search"], dependencies=[Depends(public)])


@router.get("/properties", summary="Search published listings")
def search(query: Annotated[SearchQuery, Query()], session: SessionDep, address: ClientAddress) -> SearchPage:
    rate_limit.limit("search", rate_limit.network_of(address), 120, timedelta(minutes=1))
    return service.search(session, query)


@router.get("/properties/featured", summary="Active featured listings")
def list_featured(session: SessionDep, limit: Annotated[int, Query(ge=1, le=12)] = 6) -> list[PropertyCard]:
    return service.list_featured(session, limit)


@router.get("/properties/latest", summary="Newest listings")
def list_latest(session: SessionDep, limit: Annotated[int, Query(ge=1, le=24)] = 8) -> list[PropertyCard]:
    return service.list_latest(session, limit)


@router.get("/properties/{property_id}/similar", summary="Similar published listings")
def list_similar(property_id: uuid.UUID, session: SessionDep) -> list[PropertyCard]:
    return service.list_similar(session, property_id)


@router.get("/sitemap", summary="Public addresses for search engines")
def get_sitemap(session: SessionDep) -> Sitemap:
    return service.get_sitemap(session)
