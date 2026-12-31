"""Create or recover an administrator: python -m app.seeds.create_admin

For an existing email it adds the admin role, sets a new password, turns two-step login off so that a new
phone can be set up, and ends every session. Anyone who can run this already controls the server.
"""

from getpass import getpass

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import audit
from app.core.database import get_engine
from app.core.security import hash_password
from app.modules.identity import repository
from app.modules.identity.models import User, UserRole
from app.modules.identity.passwords import password_problem
from app.modules.identity.schemas import EmailBody, FullName


def save_admin(session: Session, email: str, full_name: str, password: str) -> None:
    user = repository.user_by_email(session, email)
    existed = user is not None
    if user is None:
        user = User(email=email, full_name=full_name)
        session.add(user)
    user.password_hash = hash_password(password)
    user.status = "active"
    user.email_verified_at = user.email_verified_at or func.now()
    user.mfa_secret_encrypted = None
    user.mfa_enabled_at = None
    session.flush()
    before = repository.roles_of(session, user.id)
    for role in {"buyer", "admin"} - set(before):
        session.add(UserRole(user_id=user.id, role=role))
    repository.end_sessions(session, user.id)
    repository.cancel_tokens(session, user.id, "reset_password")
    audit.record(
        session,
        "admin_recovered" if existed else "admin_created",
        "user",
        user.id,
        before={"roles": before},
        after={"roles": sorted({*before, "buyer", "admin"})},
        reason="Command line",
    )


def main() -> None:
    try:
        email = EmailBody(email=input("Email: ").strip()).email
        full_name = TypeAdapter(FullName).validate_python(input("Full name: "))
    except ValidationError as error:
        raise SystemExit(f"Not accepted: {error.errors()[0]['msg']}") from None
    password = getpass("Password (nothing appears as you type): ")
    if problem := password_problem(password, email, full_name):
        raise SystemExit(problem)
    if getpass("Password again: ") != password:
        raise SystemExit("The two passwords are different.")
    with Session(get_engine()) as session, session.begin():
        save_admin(session, email, full_name, password)
    print(f"{email} is an administrator. Log in on the website to set up two-step login.")


if __name__ == "__main__":
    main()
