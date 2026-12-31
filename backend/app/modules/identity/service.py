"""Rules for accounts, logins and codes."""

import hmac
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import pyotp
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core import rate_limit
from app.core.errors import AppError, FieldError
from app.core.security import (
    check_password,
    decrypt,
    encrypt,
    hash_password,
    keyed_hash,
    needs_new_hash,
    new_code,
    new_token,
)
from app.modules.administration.service import get_platform_settings
from app.modules.identity import repository
from app.modules.identity.models import ConsentRecord, User, UserRole, UserSession, UserToken
from app.modules.identity.passwords import password_problem
from app.modules.identity.schemas import MfaSetup, ProfileBody, RegisterBody, UserOut
from app.modules.notifications.service import queue_email, queue_sms

PRIVILEGED = frozenset({"partner", "reviewer", "finance", "admin"})
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)
QUARTER = timedelta(minutes=15)
MAX_CODE_ATTEMPTS = 5


@dataclass(frozen=True)
class SessionLimits:
    idle: timedelta
    absolute: timedelta


ORDINARY = SessionLimits(idle=timedelta(days=7), absolute=timedelta(days=30))
STRICT = SessionLimits(idle=timedelta(minutes=30), absolute=timedelta(hours=12))


@dataclass
class CurrentUser:
    """Who is making this request, read from the database each time so that changes act at once."""

    user: User
    roles: frozenset[str]
    session: UserSession

    @property
    def needs_mfa(self) -> bool:
        """Staff and partners always need the second step. So does anyone who has turned it on."""
        return bool(self.roles & PRIVILEGED) or self.user.mfa_enabled_at is not None

    @property
    def is_complete(self) -> bool:
        return self.session.mfa_passed or not self.needs_mfa


def _now() -> datetime:
    return datetime.now(UTC)


def describe(user: User, roles: list[str] | frozenset[str]) -> UserOut:
    return UserOut.model_validate(
        {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "country_code": user.country_code,
            "roles": sorted(roles),
            "email_verified": user.email_verified_at is not None,
            "phone_verified": user.phone_verified_at is not None,
            "mfa_enabled": user.mfa_enabled_at is not None,
            "wants_to_sell": user.wants_to_sell,
            "status": user.status,
        }
    )


def add_role(session: Session, user_id: uuid.UUID, role: str) -> None:
    session.execute(insert(UserRole).values(user_id=user_id, role=role).on_conflict_do_nothing())


def require_verified_contacts(user: User) -> None:
    """Sellers must be reachable, so both the email address and the phone number are confirmed first."""
    if user.email_verified_at is None or user.phone_verified_at is None:
        raise AppError(
            403, "verification_required", "Please confirm your email address and phone number first."
        )


# ---------- Registration and email ----------


def register(session: Session, body: RegisterBody, address: str) -> None:
    """Create an account. The answer is the same if the email is already used, so nobody can test emails."""
    versions = get_platform_settings(session, "terms_version", "privacy_version")
    if (body.accept_terms_version, body.accept_privacy_version) != (
        versions["terms_version"],
        versions["privacy_version"],
    ):
        raise AppError(
            400,
            "invalid_document_version",
            "The terms or privacy notice have changed. Reload the page and read them again.",
        )
    password = body.password.get_secret_value()
    if problem := password_problem(password, body.email, body.full_name):
        raise FieldError("password", problem)
    rate_limit.limit("account-address", rate_limit.network_of(address), 20, HOUR)
    rate_limit.limit("account-email", body.email, 5, HOUR)

    # Hash before looking, so both cases take the same time. The insert itself settles any race.
    password_hash = hash_password(password)
    user_id = session.scalar(
        insert(User)
        .values(
            email=body.email,
            full_name=body.full_name,
            password_hash=password_hash,
            country_code=body.country_code,
            wants_to_sell=body.wants_to_sell,
        )
        .on_conflict_do_nothing(index_elements=["email"])
        .returning(User.id)
    )
    if user_id is None:
        queue_email(session, "account_exists", body.email)
        return

    session.add(UserRole(user_id=user_id, role="buyer"))
    consents = {
        "terms": (versions["terms_version"], True),
        "privacy": (versions["privacy_version"], True),
        "marketing": (versions["privacy_version"], body.marketing),
    }
    session.add_all(
        ConsentRecord(
            user_id=user_id, email=body.email, purpose=purpose, document_version=version, granted=granted
        )
        for purpose, (version, granted) in consents.items()
    )
    _send_link(session, user_id, body.email, "verify_email", DAY)


def _send_link(session: Session, user_id: uuid.UUID, email: str, purpose: str, valid_for: timedelta) -> None:
    """Email a new single-use link. Earlier links for the same purpose stop working."""
    repository.cancel_tokens(session, user_id, purpose)
    token = new_token()
    session.add(
        UserToken(
            user_id=user_id, purpose=purpose, token_hash=keyed_hash(token), expires_at=_now() + valid_for
        )
    )
    queue_email(session, purpose, email, user_id=user_id, secret=token)


def resend_verification(session: Session, user: User) -> None:
    if user.email_verified_at:
        return
    rate_limit.limit("verify-email", str(user.id), 3, HOUR)
    _send_link(session, user.id, user.email, "verify_email", DAY)


def verify_email(session: Session, token: str) -> None:
    user = repository.use_token(session, keyed_hash(token), "verify_email", _now())
    if user is None:
        raise _invalid_link()
    user.email_verified_at = user.email_verified_at or _now()


def _invalid_link() -> AppError:
    return AppError(400, "invalid_token", "This link has expired or was already used. Ask for a new one.")


# ---------- Login and sessions ----------


def log_in(
    session: Session, email: str, password: str, address: str, user_agent: str | None
) -> tuple[CurrentUser, str]:
    """Check the password and start a session. Returns the value for the cookie."""
    rate_limit.limit("login-address", rate_limit.network_of(address), 100, QUARTER)
    rate_limit.limit("login-email", email, 5, QUARTER)
    user = repository.user_by_email(session, email)
    correct = check_password(password, user.password_hash if user else None)
    if user is None or not correct or user.status == "deleted":
        raise AppError(401, "invalid_credentials", "Email or password is not correct.")
    rate_limit.clear("login-email", email)
    if user.status != "active":
        raise AppError(403, "account_suspended", "This account is suspended. Please contact KWELI.")

    if needs_new_hash(user.password_hash):
        user.password_hash = hash_password(password)
    now = _now()
    user.last_login_at = now
    roles = frozenset(repository.roles_of(session, user.id))
    token = new_token()
    row = UserSession(
        user_id=user.id,
        token_hash=keyed_hash(token),
        mfa_passed=False,
        ip=address,
        user_agent=(user_agent or "")[:300],
        created_at=now,
        last_seen_at=now,
        expires_at=now + _limits(roles).absolute,
    )
    session.add(row)
    return CurrentUser(user, roles, row), token


def _limits(roles: frozenset[str]) -> SessionLimits:
    return STRICT if roles & PRIVILEGED else ORDINARY


def _session_end(current: CurrentUser) -> datetime:
    """The earlier of the idle limit and the absolute limit. A new staff role shortens old sessions too."""
    limits = _limits(current.roles)
    row = current.session
    return min(row.expires_at, row.created_at + limits.absolute, row.last_seen_at + limits.idle)


def find_current_user(session: Session, token: str) -> CurrentUser | None:
    found = repository.session_by_hash(session, keyed_hash(token))
    if found is None or found[1].status != "active":
        return None
    row, user = found
    current = CurrentUser(user, frozenset(repository.roles_of(session, user.id)), row)
    now = _now()
    if _session_end(current) <= now:
        return None
    if now - row.last_seen_at > timedelta(minutes=1):  # one write a minute is enough
        row.last_seen_at = now
    return current


def renew(current: CurrentUser) -> tuple[str, datetime]:
    """Replace the cookie value, so that an older copy of it stops working."""
    token = new_token()
    current.session.token_hash = keyed_hash(token)
    current.session.last_seen_at = _now()
    return token, _session_end(current)


def log_out(current: CurrentUser) -> None:
    current.session.revoked_at = _now()


# ---------- Passwords ----------


def ask_for_reset(session: Session, email: str, address: str) -> None:
    """Never says whether the account exists."""
    rate_limit.limit("account-address", rate_limit.network_of(address), 20, HOUR)
    rate_limit.limit("reset-email", email, 3, HOUR)
    user = repository.user_by_email(session, email)
    if user and user.status == "active":
        _send_link(session, user.id, user.email, "reset_password", HOUR)


def reset_password(session: Session, token: str, new_password: str) -> None:
    # Checked before the link is used up, so a weak password does not waste it
    if problem := password_problem(new_password):
        raise FieldError("new_password", problem)
    user = repository.use_token(session, keyed_hash(token), "reset_password", _now())
    if user is None or user.status != "active":
        raise _invalid_link()
    user.email_verified_at = user.email_verified_at or _now()  # the link proved it
    _set_password(session, user, new_password, "new_password")
    repository.end_sessions(session, user.id)
    rate_limit.clear("login-email", user.email)


def change_password(session: Session, current: CurrentUser, old: str, new: str) -> None:
    user = current.user
    rate_limit.limit("password-change", str(user.id), 5, QUARTER)
    if not check_password(old, user.password_hash):
        raise AppError(
            400,
            "invalid_credentials",
            "Your current password is not correct.",
            fields={"current_password": "Your current password is not correct."},
        )
    _set_password(session, user, new, "new_password")
    repository.end_sessions(session, user.id, keep=current.session.id)
    rate_limit.clear("password-change", str(user.id))


def _set_password(session: Session, user: User, password: str, field: str) -> None:
    if problem := password_problem(password, user.email, user.full_name):
        raise FieldError(field, problem)
    user.password_hash = hash_password(password)
    repository.cancel_tokens(session, user.id, "reset_password")
    queue_email(session, "password_changed", user.email, user_id=user.id)


# ---------- Profile and phone ----------


def update_profile(session: Session, user: User, body: ProfileBody) -> None:
    changes = body.model_dump(exclude_unset=True)
    if "phone" in changes:
        _set_phone(session, user, changes.pop("phone"))
    for name, value in changes.items():
        setattr(user, name, value)


def _set_phone(session: Session, user: User, phone: str | None) -> None:
    if phone != user.phone:
        user.phone = phone
        user.phone_verified_at = None
        repository.cancel_tokens(session, user.id, "verify_phone")


def send_phone_code(session: Session, user: User, phone: str) -> None:
    if phone == user.phone and user.phone_verified_at:
        return
    # Each text costs money, so there are limits for the person, the number and the whole site
    rate_limit.limit("sms-user", str(user.id), 3, HOUR)
    rate_limit.limit("sms-number", phone, 10, DAY)
    daily = get_platform_settings(session, "sms_daily_limit")["sms_daily_limit"]
    rate_limit.limit("sms-site", "all", int(daily), DAY)
    _set_phone(session, user, phone)
    repository.cancel_tokens(session, user.id, "verify_phone")
    code = new_code()
    session.add(
        UserToken(
            user_id=user.id,
            purpose="verify_phone",
            token_hash=_code_hash(user, code),
            expires_at=_now() + timedelta(minutes=10),
        )
    )
    queue_sms(session, "phone_code", phone, user_id=user.id, secret=code)


def _code_hash(user: User, code: str) -> bytes:
    return keyed_hash(f"{user.id}:{user.phone}:{code}")


def verify_phone(session: Session, user: User, code: str) -> None:
    token = repository.current_code(session, user.id, _now())
    if token is None or token.attempts >= MAX_CODE_ATTEMPTS:
        raise AppError(400, "invalid_code", "This code has expired. Ask for a new one.")
    if token.token_hash != _code_hash(user, code):
        token.attempts += 1
        left = MAX_CODE_ATTEMPTS - token.attempts
        message = "That code is not correct." if left else "Too many wrong codes. Ask for a new one."
        raise AppError(400, "invalid_code", message, keep_changes=True)
    token.used_at = _now()
    user.phone_verified_at = _now()


# ---------- Two-step login ----------


def set_up_mfa(current: CurrentUser) -> MfaSetup:
    """Create a secret for an authenticator app. It counts only after the first correct code."""
    user = current.user
    if user.mfa_enabled_at:
        raise AppError(409, "mfa_already_enabled", "Two-step login is already on.")
    secret = pyotp.random_base32()
    user.mfa_secret_encrypted = encrypt(secret)
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="KWELI")
    return MfaSetup(secret=secret, otpauth_uri=uri)


def verify_mfa(session: Session, current: CurrentUser, code: str) -> str:
    """Accept the code, finish set-up if needed, and return a new cookie value."""
    user = current.user
    wrong = AppError(400, "invalid_code", "That code is not correct. Check the time on your phone.")
    rate_limit.limit("mfa", str(user.id), 5, QUARTER)
    if user.mfa_secret_encrypted is None:
        raise wrong
    if not _code_matches(user, decrypt(user.mfa_secret_encrypted), code):
        raise wrong
    rate_limit.clear("mfa", str(user.id))
    if user.mfa_enabled_at is None:
        user.mfa_enabled_at = _now()
        # Other devices logged in with the password alone. They must log in again.
        repository.end_sessions(session, user.id, keep=current.session.id)
    current.session.mfa_passed = True
    return renew(current)[0]


def _code_matches(user: User, secret: str, code: str) -> bool:
    totp = pyotp.TOTP(secret)
    now = _now()
    for step in (-1, 0, 1):  # allow a phone clock that is up to 30 seconds wrong
        if hmac.compare_digest(totp.generate_otp(totp.timecode(now) + step), code):
            try:  # each code works once, so one that was seen by somebody else is useless
                rate_limit.limit("mfa-code", f"{user.id}:{totp.timecode(now) + step}", 1, DAY)
            except AppError:
                return False
            return True
    return False
