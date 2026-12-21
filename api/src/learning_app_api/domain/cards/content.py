"""What a card asks. One card gives one or several things to review, its parts, each with its
own schedule (D-147). They are worked out from the card, never stored."""

import re
from dataclasses import dataclass
from enum import StrEnum

from learning_app_api.domain.cards.text import clean_text

FRONT = "front"
BACK = "back"

# As in Anki: {{c1::hidden::hint}}. Only the start is a pattern: one for the whole hole takes
# minutes on a text made of unfinished ones.
HOLE_START = re.compile(r"\{\{c([1-9]\d{0,2})::")
HOLE_END = "}}"
# The site shows this mark as highlighted text.
HIGHLIGHT = "=="


class Kind(StrEnum):
    ONE_WAY = "one_way"
    BOTH_WAYS = "both_ways"
    CLOZE = "cloze"


class NoHole(ValueError):
    """A cloze text that hides nothing asks nothing."""


@dataclass(frozen=True)
class Content:
    """`front` and `back` are the faces. For a cloze card: the text with its holes, and the
    extra that comes with the answer, which can be empty (D-92)."""

    kind: Kind
    front: str
    back: str


@dataclass(frozen=True)
class Faces:
    question: str
    answer: str
    # Shown with the answer, never before.
    extra: str = ""


def clean_back(kind: Kind, text: str, *, max_chars: int) -> str:
    if kind is Kind.CLOZE and not text.strip():
        return ""
    return clean_text(text, max_chars=max_chars)


def clean_front(kind: Kind, text: str, *, max_chars: int) -> str:
    text = clean_text(text, max_chars=max_chars)
    if kind is Kind.CLOZE and not _holes(text):
        raise NoHole
    return text


def parts_of(kind: Kind, front: str | None) -> list[str]:
    """`front` only matters for a cloze card: one part per number, whatever the number of
    holes that carry it."""
    match kind:
        case Kind.ONE_WAY:
            return [FRONT]
        case Kind.BOTH_WAYS:
            return [FRONT, BACK]
        case Kind.CLOZE:
            return [
                f"c{number}" for number in sorted({hole.number for hole in _holes(front or "")})
            ]


def faces_of(content: Content, part: str) -> Faces:
    if content.kind is not Kind.CLOZE:
        if part == BACK:
            return Faces(content.back, content.front)
        return Faces(content.front, content.back)

    question, answer, done = [], [], 0
    for hole in _holes(content.front):
        before = content.front[done : hole.start]
        done = hole.end
        asked = hole.part == part
        question += [before, f"[{hole.hint or '…'}]" if asked else hole.hidden]
        answer += [before, f"{HIGHLIGHT}{hole.hidden}{HIGHLIGHT}" if asked else hole.hidden]
    rest = content.front[done:]
    return Faces("".join([*question, rest]), "".join([*answer, rest]), content.back)


@dataclass(frozen=True)
class _Hole:
    number: int
    hidden: str
    hint: str
    start: int
    end: int

    @property
    def part(self) -> str:
        return f"c{self.number}"


def _holes(text: str) -> list[_Hole]:
    holes: list[_Hole] = []
    place = 0
    while start := HOLE_START.search(text, place):
        end = text.find(HOLE_END, start.end())
        if end < 0:
            break
        hidden, _, hint = text[start.end() : end].partition("::")
        place = end + len(HOLE_END)
        holes.append(_Hole(int(start[1]), hidden, hint, start.start(), place))
    return holes
