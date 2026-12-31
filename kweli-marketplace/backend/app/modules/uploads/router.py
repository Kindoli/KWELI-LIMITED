"""Upload links."""

from fastapi import APIRouter

from app.core.dependencies import SignedIn
from app.modules.uploads import service
from app.modules.uploads.schemas import UploadBody, UploadLink

router = APIRouter(prefix="/uploads", tags=["Uploads"])


@router.post("", status_code=201, summary="Get a short-lived upload link")
def create_upload(body: UploadBody, current: SignedIn) -> UploadLink:
    return service.create_link(current.user.id, body)
