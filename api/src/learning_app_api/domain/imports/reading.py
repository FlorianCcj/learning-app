"""What every format gives once read: cards, and why the rest is not one."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from enum import StrEnum

from learning_app_api.domain.cards.text import TextRefused, clean_line, clean_text

# A report quotes the file to help find the line, not to keep it.
QUOTE_MAX_CHARS = 80


class Reason(StrEnum):
    FRONT_EMPTY = "front_empty"
    FRONT_TOO_LONG = "front_too_long"
    BACK_EMPTY = "back_empty"
    BACK_TOO_LONG = "back_too_long"
    LINE_UNREADABLE = "line_unreadable"
    COMMENT_LINE = "comment_line"
    DUPLICATE = "duplicate"
    # The card is imported; these only warn.
    SAME_FRONT = "same_front"
    HEADER_UNKNOWN = "header_unknown"
    HEADER_INVALID = "header_invalid"
    HEADER_NOT_APPLIED = "header_not_applied"
    COLUMN_NOT_IMPORTED = "column_not_imported"
    LABEL_TOO_LONG = "label_too_long"
    LABEL_LIMIT = "label_limit"
    # A name that the person already gave to a folder: putting cards there would share them.
    LABEL_IS_FOLDER = "label_is_folder"
    PUBLIC_TAG_LIMIT = "public_tag_limit"
    TEXT_OUTSIDE_CARDS = "text_outside_cards"
    # Anki: not imported (D-91).
    IMAGE_OCCLUSION = "image_occlusion"
    NO_HOLE = "no_hole"
    # Anki: imported, and pointed out (D-10, D-49).
    MEDIA_LEFT_OUT = "media_left_out"
    CUSTOM_NOTE_TYPE = "custom_note_type"


# These lines did not become a card.
REFUSALS = frozenset(
    {
        Reason.FRONT_EMPTY,
        Reason.FRONT_TOO_LONG,
        Reason.BACK_EMPTY,
        Reason.BACK_TOO_LONG,
        Reason.LINE_UNREADABLE,
        Reason.COMMENT_LINE,
        Reason.DUPLICATE,
        Reason.IMAGE_OCCLUSION,
        Reason.NO_HOLE,
    }
)


@dataclass(frozen=True)
class Note:
    reason: Reason
    line: int
    text: str = ""


@dataclass(frozen=True)
class ImportedCard:
    line: int
    front: str
    back: str
    labels: tuple[str, ...] = ()


@dataclass(frozen=True)
class Limits:
    name_chars: int
    card_chars: int
    label_chars: int = 50
    # On one card or one deck: each one is a line to write (#50). More than anyone uses.
    labels: int = 50
    public_tags: int = 5
    public_tag_chars: int = 30


@dataclass
class Reading:
    deck_name: str | None = None
    separator: str | None = None
    # On the deck, on all its cards, and ready for when it is published.
    deck_labels: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    public_tags: list[str] = field(default_factory=list)
    cards: list[ImportedCard] = field(default_factory=list)
    notes: list[Note] = field(default_factory=list)

    def note(self, reason: Reason, line: int, text: str = "") -> None:
        self.notes.append(Note(reason, line, " ".join(text.split())[:QUOTE_MAX_CHARS]))

    def add(
        self, line: int, front: str, back: str, limits: Limits, labels: tuple[str, ...] = ()
    ) -> None:
        """Same rules as a card typed on screen."""
        faces = {}
        for name, text in (("front", front), ("back", back)):
            try:
                faces[name] = clean_text(text, max_chars=limits.card_chars)
            except TextRefused as refused:
                self.note(Reason(f"{name}_{refused.problem}"), line, front or back)
                return
        self.cards.append(ImportedCard(line, **faces, labels=labels))


def first_labels(
    names: list[str], line: int, limits: Limits, note: Callable[[Reason, int, str], None]
) -> list[str]:
    """As many as the limit; `note` says what is left out."""
    if len(names) > limits.labels:
        note(Reason.LABEL_LIMIT, line, " ".join(names[limits.labels :]))
    return names[: limits.labels]


def deck_name_from(file_name: str, limits: Limits) -> str | None:
    """The name of the file, without its extension."""
    name = file_name.rpartition(".")[0] or file_name
    try:
        return clean_line(name[: limits.name_chars], max_chars=limits.name_chars)
    except TextRefused:
        return None


def without_duplicates(
    cards: Iterable[ImportedCard], existing: Iterable[tuple[str, str]]
) -> tuple[list[ImportedCard], list[Note]]:
    """The cards to add, and what to say about the others (D-76): an identical card is left
    out, a card with the same front and another back is imported and pointed out."""
    known = set(existing)
    fronts = {front for front, _ in known}
    fresh, notes = [], []
    for card in cards:
        if (card.front, card.back) in known:
            notes.append(Note(Reason.DUPLICATE, card.line, card.front[:QUOTE_MAX_CHARS]))
            continue
        if card.front in fronts:
            notes.append(Note(Reason.SAME_FRONT, card.line, card.front[:QUOTE_MAX_CHARS]))
        known.add((card.front, card.back))
        fronts.add(card.front)
        fresh.append(card)
    return fresh, notes
