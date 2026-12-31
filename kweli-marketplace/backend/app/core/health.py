"""Is the API alive, and can it reach the database?"""

import logging
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.core.database import get_engine
from app.core.dependencies import public
from app.core.errors import AppError

logger = logging.getLogger("kweli.health")
router = APIRouter(tags=["Health"], dependencies=[Depends(public)])


class HealthStatus(BaseModel):
    status: Literal["ok"]


class ReadyStatus(HealthStatus):
    database: Literal["ok"]


@router.get("/health", summary="Is the process alive?")
async def health() -> HealthStatus:
    return HealthStatus(status="ok")


@router.get("/health/ready", summary="Can it reach the database? Not available through the website.")
def ready() -> ReadyStatus:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except OperationalError as error:
        # The type only: the full text can contain the database address
        logger.error("Database check failed: %s", type(error.orig).__name__)
        raise AppError(503, "database_unavailable", "The database cannot be reached.") from error
    return ReadyStatus(status="ok", database="ok")
