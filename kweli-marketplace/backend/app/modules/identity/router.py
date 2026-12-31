"""Account endpoints."""

from fastapi import APIRouter, BackgroundTasks, Depends, Request, Response

from app.core.config import get_settings
from app.core.dependencies import (
    ClientAddress,
    HalfSignedIn,
    SessionDep,
    SignedIn,
    cookie_name,
    public,
)
from app.modules.identity import service
from app.modules.identity.schemas import (
    ChangePasswordBody,
    CodeBody,
    EmailBody,
    LoginBody,
    LoginResult,
    Me,
    MfaResult,
    MfaSetup,
    PhoneBody,
    ProfileBody,
    RegisterBody,
    ResetPasswordBody,
    SessionExpiry,
    TokenBody,
    UserOut,
)
from app.modules.notifications.service import send_queued
from app.modules.sellers.service import list_memberships

auth = APIRouter(prefix="/auth", tags=["Authentication"])
users = APIRouter(prefix="/users/me", tags=["Users and privacy"])
PUBLIC = [Depends(public)]


def _set_cookie(response: Response, token: str) -> None:
    """HttpOnly hides the value from scripts. The second cookie only tells the page to show "My account"."""
    secure = not get_settings().is_local
    age = int(service.ORDINARY.absolute.total_seconds())  # the API ends the session earlier if it must
    response.set_cookie(cookie_name(), token, max_age=age, httponly=True, secure=secure, samesite="lax")
    response.set_cookie("kweli_signed_in", "1", max_age=age, secure=secure, samesite="lax")


# ---------- Registration and email ----------


@auth.post("/register", status_code=202, dependencies=PUBLIC, summary="Create an account")
def register(
    body: RegisterBody, session: SessionDep, address: ClientAddress, background: BackgroundTasks
) -> None:
    service.register(session, body, address)
    background.add_task(send_queued)


@auth.post("/verify-email", status_code=204, dependencies=PUBLIC, summary="Confirm an email address")
def verify_email(body: TokenBody, session: SessionDep) -> None:
    service.verify_email(session, body.token)


@auth.post("/verify-email/resend", status_code=202, summary="Send the email link again")
def resend(current: SignedIn, session: SessionDep, background: BackgroundTasks) -> None:
    service.resend_verification(session, current.user)
    background.add_task(send_queued)


# ---------- Login and sessions ----------


@auth.post("/login", dependencies=PUBLIC, summary="Start a session")
def log_in(
    body: LoginBody, request: Request, response: Response, session: SessionDep, address: ClientAddress
) -> LoginResult:
    current, token = service.log_in(
        session, body.email, body.password.get_secret_value(), address, request.headers.get("user-agent")
    )
    _set_cookie(response, token)
    return LoginResult(
        user=service.describe(current.user, current.roles), mfa_required=not current.is_complete
    )


@auth.post("/logout", status_code=204, summary="End this session")
def log_out(current: HalfSignedIn, response: Response) -> None:
    service.log_out(current)
    secure = not get_settings().is_local
    response.delete_cookie(cookie_name(), httponly=True, secure=secure, samesite="lax")
    response.delete_cookie("kweli_signed_in", secure=secure, samesite="lax")


@auth.post("/refresh", summary="Replace the session value and extend it")
def refresh(current: SignedIn, response: Response) -> SessionExpiry:
    token, expires_at = service.renew(current)
    _set_cookie(response, token)
    return SessionExpiry(expires_at=expires_at)


@auth.get("/me", summary="Current user, roles and sellers")
def me(current: SignedIn, session: SessionDep) -> Me:
    return Me.model_validate(
        {
            "user": service.describe(current.user, current.roles),
            "sellers": [row._asdict() for row in list_memberships(session, current.user.id)],
        }
    )


# ---------- Passwords ----------


@auth.post("/forgot-password", status_code=202, dependencies=PUBLIC, summary="Send a reset link")
def forgot_password(
    body: EmailBody, session: SessionDep, address: ClientAddress, background: BackgroundTasks
) -> None:
    service.ask_for_reset(session, body.email, address)
    background.add_task(send_queued)


@auth.post("/reset-password", status_code=204, dependencies=PUBLIC, summary="Set a new password")
def reset_password(body: ResetPasswordBody, session: SessionDep, background: BackgroundTasks) -> None:
    service.reset_password(session, body.token, body.new_password.get_secret_value())
    background.add_task(send_queued)


# ---------- Phone ----------


@auth.post("/phone/send-code", status_code=202, summary="Text a one-time code")
def send_phone_code(
    body: PhoneBody, current: SignedIn, session: SessionDep, background: BackgroundTasks
) -> None:
    service.send_phone_code(session, current.user, body.phone)
    background.add_task(send_queued)


@auth.post("/phone/verify", status_code=204, summary="Confirm the code")
def verify_phone(body: CodeBody, current: SignedIn, session: SessionDep) -> None:
    service.verify_phone(session, current.user, body.code)


# ---------- Two-step login ----------


@auth.post("/mfa/setup", summary="Start two-step login")
def set_up_mfa(current: HalfSignedIn) -> MfaSetup:
    return service.set_up_mfa(current)


@auth.post("/mfa/verify", summary="Finish set-up, or the second login step")
def verify_mfa(body: CodeBody, current: HalfSignedIn, session: SessionDep, response: Response) -> MfaResult:
    _set_cookie(response, service.verify_mfa(session, current, body.code))
    return MfaResult(mfa_passed=True)


# ---------- Profile ----------


@users.get("", summary="Read my profile")
def read_profile(current: SignedIn) -> UserOut:
    return service.describe(current.user, current.roles)


@users.patch("", summary="Change my profile")
def change_profile(body: ProfileBody, current: SignedIn, session: SessionDep) -> UserOut:
    service.update_profile(session, current.user, body)
    return service.describe(current.user, current.roles)


@users.post("/password", status_code=204, summary="Change my password")
def change_password(
    body: ChangePasswordBody, current: SignedIn, session: SessionDep, background: BackgroundTasks
) -> None:
    service.change_password(
        session, current, body.current_password.get_secret_value(), body.new_password.get_secret_value()
    )
    background.add_task(send_queued)
