"""What identifies a person to the others: a pseudonym, never a name nor an address (D-60)."""

import re
import unicodedata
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
    """Not a proof that it exists: only Google gives one (D-163). This tells an address from a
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


def sign_in_key(typed: str) -> str:
    """What names an account at the door: the key of a pseudonym, or an address. The attempts are
    counted under it and the account is looked for with it, as it is: cleaning it again could open
    an account whose attempts are counted elsewhere."""
    return clean_email(typed) if looks_like_email(typed) else pseudonym_key(typed)


# Enough for a sentence: a setting would help nobody.
PASSWORD_MAX_CHARS = 128
# As sent, before its accents are put together: a character is then written with four at most, so
# the longest password always fits. This is what bounds the work, and it is checked first.
PASSWORD_MAX_TYPED = 1024


class PasswordRefused(ValueError):
    """The code is for the site; the limit is the one that was passed."""

    def __init__(self, code: str, limit: int) -> None:
        super().__init__(code)
        self.code = code
        self.limit = limit


def normal_password(typed: str) -> str:
    """An `é` typed on two devices can be written in two ways: it stays the same password. Nothing
    else changes, neither capitals nor spaces."""
    if len(typed) > PASSWORD_MAX_TYPED:
        raise PasswordRefused("password_too_long", PASSWORD_MAX_CHARS)
    return unicodedata.normalize("NFC", typed)


def clean_password(typed: str, *, min_chars: int) -> str:
    password = normal_password(typed)
    if len(password) < min_chars:
        raise PasswordRefused("password_too_short", min_chars)
    if len(password) > PASSWORD_MAX_CHARS:
        raise PasswordRefused("password_too_long", PASSWORD_MAX_CHARS)
    return password
