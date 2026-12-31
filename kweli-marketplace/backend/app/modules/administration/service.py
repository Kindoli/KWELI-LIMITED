"""Operating settings."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.administration.models import PlatformSetting


def get_platform_settings(session: Session, *keys: str) -> dict[str, Any]:
    """Read settings by name. A missing one is a set-up mistake, so it fails loudly."""
    statement = select(PlatformSetting.key, PlatformSetting.value).where(PlatformSetting.key.in_(keys))
    found = {key: value for key, value in session.execute(statement)}
    if missing := set(keys) - found.keys():
        raise RuntimeError(f"Settings missing: {sorted(missing)}. Run python -m app.seeds.uganda")
    return found
