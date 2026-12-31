"""What the upload endpoint accepts and returns."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# More purposes are added with the features that need them
Purpose = Literal["property_image", "property_document"]


class UploadBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    purpose: Purpose
    content_type: str = Field(max_length=100)
    size_bytes: int = Field(gt=0)


class UploadLink(BaseModel):
    upload_key: str
    upload_url: str
    expires_at: datetime
