"""A pasted list of people to invite in a group: what to do with each line (D-88, CA-43). Whether
an address has an account is never part of it (D-62)."""

import re
from dataclasses import dataclass, field
from enum import StrEnum

from learning_app_api.domain.accounts import clean_email, looks_like_email, pseudonym_key

# A line, a comma or a semicolon: what a spreadsheet or a mail client gives.
SEPARATORS = re.compile(r"[\n,;\t]+")
PSEUDONYM = re.compile(r"@?([^\s@]+)")


class Line(StrEnum):
    ADDRESS = "address"
    PSEUDONYM = "pseudonym"
    DUPLICATE = "duplicate"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Invitee:
    text: str
    line: Line
    # The address, or the pseudonym without its "@".
    value: str = ""


@dataclass
class Invitees:
    found: list[Invitee] = field(default_factory=list)

    @property
    def valid(self) -> list[Invitee]:
        return [one for one in self.found if one.line in (Line.ADDRESS, Line.PSEUDONYM)]


def read_invitees(
    text: str, known: set[str], *, max_lines: int, addresses: bool = True
) -> Invitees:
    """`known`: the keys of the pseudonyms that exist. Only the first `max_lines` are read.
    `addresses`: false where nothing proves them, and each one is then not recognized (D-163)."""
    read = Invitees()
    seen: set[str] = set()
    for part in [part.strip() for part in SEPARATORS.split(text) if part.strip()][:max_lines]:
        if looks_like_email(part):
            key = clean_email(part)
            value, line = (key, Line.ADDRESS) if addresses else ("", Line.UNKNOWN)
        else:
            match = PSEUDONYM.fullmatch(part)
            value = match[1] if match else ""
            key = pseudonym_key(value) if value else ""
            line = Line.PSEUDONYM if key in known else Line.UNKNOWN
        if line is not Line.UNKNOWN and key in seen:
            line = Line.DUPLICATE
        seen.add(key)
        read.found.append(Invitee(part, line, value))
    return read
