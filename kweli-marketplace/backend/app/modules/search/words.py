"""Turns what a visitor types into words worth searching for."""

import re
from dataclasses import dataclass, field

from app.modules.properties.schemas import Kind

REFERENCE = re.compile(r"^\s*(KW-P-\d{6,})\s*$", re.IGNORECASE)

# Words in nearly every search. They describe what KWELI is, so they narrow nothing down.
IGNORED = frozenset(
    "a an and any are at be but by can cheap do for from has have i in is it me my near need of on or our "
    "properties property sale sell buy selling buying some that the there this to uganda want we which with "
    "would you your".split()
)
KINDS: dict[str, Kind] = {"land": "land", "home": "home", "homes": "home", "house": "home", "houses": "home"}


@dataclass
class Words:
    text: list[str] = field(default_factory=list)
    kinds: set[Kind] = field(default_factory=set)


def understand(typed: str) -> Words:
    """ "Land for sale in Kira" becomes the word "kira" among land. A title rarely repeats the word "land"."""
    words = Words()
    for word in re.findall(r"\w+", typed.lower()):
        if word in KINDS:
            words.kinds.add(KINDS[word])
        elif word not in IGNORED:
            words.text.append(word)
    words.text = words.text[:10]
    return words
