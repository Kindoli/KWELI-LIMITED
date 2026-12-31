"""Location endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import SessionDep, public
from app.modules.geography import service
from app.modules.geography.schemas import DistrictItem, LocationItem, LocationPage, LocationQuery, Slug

router = APIRouter(tags=["Geography and reference"], dependencies=[Depends(public)])


@router.get("/locations", summary="Places for search and forms")
def list_locations(session: SessionDep, query: Annotated[LocationQuery, Query()]) -> list[LocationItem]:
    return service.list_locations(session, query)


@router.get("/districts", summary="Districts for forms")
def list_districts(session: SessionDep) -> list[DistrictItem]:
    return service.list_districts(session)


@router.get("/locations/{slug}", summary="Location page data")
def get_location(session: SessionDep, slug: Slug) -> LocationPage:
    return service.get_location_page(session, slug)
