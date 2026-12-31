"""The words of every message. Each function returns a subject and paragraphs.

Never put text typed by a user here. Anyone could register another person's email address and use our
message to send them their own words.
"""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Email:
    subject: str
    paragraphs: list[str]
    button: tuple[str, str] | None = None  # label and address


def verify_email(site: str, secret: str) -> Email:
    return Email(
        "Confirm your email address",
        [
            "Hello,",
            "Please confirm that this email address is yours. The link works once, for 24 hours.",
            "If you did not create a KWELI account, ignore this message.",
        ],
        ("Confirm my email", f"{site}/verify-email#token={secret}"),
    )


def account_exists(site: str, _: str) -> Email:
    return Email(
        "You already have a KWELI account",
        [
            "Hello,",
            "Someone tried to create a KWELI account with this email address, but you already have one.",
            "If it was you, log in. You can choose a new password there if you have forgotten yours.",
            "If it was not you, there is nothing to do. Your account has not changed.",
        ],
        ("Log in", f"{site}/login"),
    )


def reset_password(site: str, secret: str) -> Email:
    return Email(
        "Choose a new password",
        [
            "Hello,",
            "Use this link to choose a new password. It works once, for 60 minutes.",
            "If you did not ask for this, ignore this message. Your password has not changed.",
        ],
        ("Choose a new password", f"{site}/reset-password#token={secret}"),
    )


def password_changed(site: str, _: str) -> Email:
    return Email(
        "Your password was changed",
        [
            "Hello,",
            "The password of your KWELI account was just changed.",
            "If this was not you, choose a new password now.",
        ],
        ("Choose a new password", f"{site}/forgot-password"),
    )


EMAILS: dict[str, Callable[[str, str], Email]] = {
    "verify_email": verify_email,
    "account_exists": account_exists,
    "reset_password": reset_password,
    "password_changed": password_changed,
}

TEXT_MESSAGES: dict[str, Callable[[str], str]] = {
    "phone_code": lambda code: f"{code} is your KWELI code. It works for 10 minutes. Never share it.",
}
