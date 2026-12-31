"""Which passwords are allowed. Length matters most, so symbols and capitals are not demanded."""

import gzip
from functools import lru_cache
from pathlib import Path

MIN_LENGTH = 12
MAX_LENGTH = 128


@lru_cache
def _common_passwords() -> frozenset[str]:
    """The most used passwords of 12 or more characters, from SecLists (MIT licence)."""
    data = Path(__file__).with_name("common_passwords.txt.gz").read_bytes()
    return frozenset(gzip.decompress(data).decode().splitlines())


def password_problem(password: str, *personal: str) -> str | None:
    """Say what is wrong, or None. `personal` holds words that are easy to guess, such as the email."""
    if len(password) < MIN_LENGTH:
        return f"Use at least {MIN_LENGTH} characters."
    if len(password) > MAX_LENGTH:
        return f"Use at most {MAX_LENGTH} characters."
    lowered = password.lower()
    if lowered in _common_passwords() or len(set(lowered)) < 5:
        return "This password is too common. Try a few unrelated words."
    if lowered in (word.lower() for word in personal):
        return "Do not use your email address or name as your password."
    return None
