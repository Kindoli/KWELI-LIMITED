"""Hashing, random values and encryption. Rules about accounts live in the identity module."""

import base64
import hashlib
import hmac
import secrets
import unicodedata

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.core.config import get_settings

# Settings recommended by OWASP for Argon2id: 19 MB of memory for each check keeps a small server safe
_hasher = PasswordHasher(memory_cost=19456, time_cost=2, parallelism=1)

# Checked when an email is unknown, so the answer takes the same time as for a real account
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe(32))


def _normalise(password: str) -> str:
    """The same accented letter can be typed in two ways. Treat both as equal."""
    return unicodedata.normalize("NFKC", password)


def hash_password(password: str) -> str:
    return _hasher.hash(_normalise(password))


def check_password(password: str, password_hash: str | None) -> bool:
    try:
        return _hasher.verify(password_hash or _DUMMY_HASH, _normalise(password)) and bool(password_hash)
    except (VerifyMismatchError, InvalidHashError):
        return False


def new_token() -> str:
    """256 random bits, for cookies and links."""
    return secrets.token_urlsafe(32)


def new_code() -> str:
    """Six random digits, for text messages."""
    return f"{secrets.randbelow(1_000_000):06d}"


def _key(purpose: str) -> bytes:
    """One secret setting gives a separate key for each purpose."""
    secret = get_settings().field_encryption_key.get_secret_value().encode()
    return HKDF(algorithm=SHA256(), length=32, salt=None, info=purpose.encode()).derive(secret)


def keyed_hash(value: str) -> bytes:
    """A fingerprint that cannot be reversed by trying every value, because it also needs our key."""
    return hmac.new(_key("hash"), value.encode(), hashlib.sha256).digest()


def encrypt(text: str) -> bytes:
    return Fernet(base64.urlsafe_b64encode(_key("encrypt"))).encrypt(text.encode())


def decrypt(data: bytes) -> str:
    return Fernet(base64.urlsafe_b64encode(_key("encrypt"))).decrypt(data).decode()


def needs_new_hash(password_hash: str) -> bool:
    """True if our settings have become stricter since this password was saved."""
    return _hasher.check_needs_rehash(password_hash)
