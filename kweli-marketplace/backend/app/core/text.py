"""Checks and changes for text that people type."""

import re
import unicodedata


def plain_text(value: str) -> str:
    """One line without hidden characters."""
    if not value.isprintable():
        raise ValueError("Remove line breaks and hidden characters.")
    return value


def clean_paragraphs(value: str) -> str:
    """Several lines are welcome. Other hidden characters are removed."""
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    return "".join(c for c in value if c == "\n" or c.isprintable()).strip()


def slugify(value: str) -> str:
    """'25 decimals in Kira!' becomes '25-decimals-in-kira', for use in a page address."""
    ascii_only = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_only.lower()).strip("-")[:60].strip("-")
