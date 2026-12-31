"""Things an endpoint can ask for: a database session, the current user, a role."""

from collections.abc import Callable
from ipaddress import ip_address
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_session
from app.core.errors import AppError
from app.modules.identity.service import CurrentUser, find_current_user

# scope="function" saves the transaction before the answer is sent, so a failed save is never
# reported as success
SessionDep = Annotated[Session, Depends(get_session, scope="function")]


def cookie_name() -> str:
    """Browsers accept a name that starts with __Host- only over HTTPS and only from this exact site."""
    return "kweli_session" if get_settings().is_local else "__Host-kweli_session"


# Every endpoint must use one of the four functions below. A test fails if one does not.


def public() -> None:
    """Anyone may call this endpoint."""


def half_signed_in(request: Request, session: SessionDep) -> CurrentUser:
    """The password was correct, but the second step may still be missing. Only for the login itself."""
    token = request.cookies.get(cookie_name())
    current = find_current_user(session, token) if token else None
    if current is None:
        raise AppError(401, "not_authenticated", "Please log in.")
    return current


HalfSignedIn = Annotated[CurrentUser, Depends(half_signed_in, scope="function")]


def signed_in(current: HalfSignedIn) -> CurrentUser:
    """Any active account that has finished logging in."""
    if not current.is_complete:
        raise AppError(403, "mfa_required", "Please finish two-step login.")
    return current


SignedIn = Annotated[CurrentUser, Depends(signed_in, scope="function")]


def require_role(*roles: str) -> Callable[[CurrentUser], CurrentUser]:
    """Only these roles. An administrator may also do what reviewers and finance do."""
    allowed = {*roles, "admin"} if {"reviewer", "finance"} & set(roles) else set(roles)

    def has_role(current: SignedIn) -> CurrentUser:
        if not allowed & current.roles:
            raise AppError(403, "forbidden", "Your account does not have access to this.")
        return current

    return has_role


def client_address(request: Request) -> str:
    """The visitor's address. The website sets this header, and only the website can reach the API."""
    direct = request.client.host if request.client else ""
    for value in (request.headers.get("x-kweli-client-ip", ""), direct):
        try:
            return str(ip_address(value))
        except ValueError:
            continue
    return "0.0.0.0"  # noqa: S104  (unknown, not an address to listen on)


ClientAddress = Annotated[str, Depends(client_address)]
