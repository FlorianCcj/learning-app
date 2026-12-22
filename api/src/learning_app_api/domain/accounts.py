"""What identifies a person to the others: a pseudonym, never a name nor an address (D-60)."""

import re
from dataclasses import dataclass

from learning_app_api.domain.labels.names import key_of

MIN_CHARS = 3
# Once without capitals nor accents. No other alphabet: two pseudonyms that look the same on
# screen could belong to two persons.
ALLOWED = re.compile(r"[a-z0-9_.-]+")


@dataclass(frozen=True)
class Identity:
    """Who Google says this is."""

    google_id: str
    email: str


def clean_pseudonym(text: str, *, max_chars: int) -> str | None:
    """None if it cannot be one. The `@` shown on screen can be typed too."""
    name = text.strip().removeprefix("@")
    fits = MIN_CHARS <= len(name) <= max_chars
    return name if fits and ALLOWED.fullmatch(pseudonym_key(name)) else None


def pseudonym_key(name: str) -> str:
    """Two pseudonyms with the same key are the same one."""
    return key_of(name.strip().removeprefix("@"))


# The longest address that mail accepts (RFC 5321).
EMAIL_MAX_CHARS = 254


def looks_like_email(text: str) -> bool:
    """Google checks the addresses of those who sign in; this only tells an address from a
    pseudonym. No regex, whose time could grow with the square of the text (#46)."""
    text = text.strip()
    name, _, host = text.partition("@")
    return (
        len(text) <= EMAIL_MAX_CHARS
        and text.split() == [text]
        and bool(name)
        and "@" not in host
        and "." in host[1:-1]
    )


def clean_email(address: str) -> str:
    return address.strip().casefold()
