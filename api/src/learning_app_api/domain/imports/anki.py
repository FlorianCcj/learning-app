"""Reads the content of an Anki collection (D-91): neither progress, nor images, nor sounds
(D-10, D-49). Opening the package, whatever its version, is the store's (`anki_package`): this
only decides what becomes a card. Note types are told apart by their structure, never by their
name, which changes with the language of Anki."""

import re
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field

from learning_app_api.domain.cards.content import Content, Kind, NoHole, clean_back, clean_front
from learning_app_api.domain.cards.text import TextRefused, clean_line
from learning_app_api.domain.imports.reading import (
    QUOTE_MAX_CHARS,
    Limits,
    Note,
    Reason,
    first_labels,
)
from learning_app_api.domain.imports.rich_text import to_markdown
from learning_app_api.domain.labels.names import clean_names

FIELD_SEPARATOR = "\x1f"
# In the latest version, the levels of a deck name are kept apart by this character.
LEVEL_SEPARATOR = "\x1f"
# A tag stops at the next one: the time grows with the length of the field, not its square (#26).
MEDIA = re.compile(r"<img\b[^<>]*>|\[sound:[^\[\]]*\]", re.IGNORECASE)
# How much longer than the text of a card its HTML can be. Past that, the face is too long whatever
# its text, and is not converted: that alone would take long (#47).
MARKUP_RATIO = 20
# How much HTML is read to quote the start of a note in the report.
QUOTE_SOURCE_CHARS = 2_000


class AnkiRefused(ValueError):
    """`code` goes to the person, translated by the site."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class AnkiCard:
    line: int
    content: Content
    labels: tuple[str, ...]


@dataclass
class AnkiReading:
    # Deck name, as in Anki: "Parent::Child", and its cards.
    decks: dict[str, list[AnkiCard]] = field(default_factory=lambda: defaultdict(list))
    # `line`: the place of the note in the file, from 1.
    notes: list[Note] = field(default_factory=list)

    def note(self, reason: Reason, line: int, text: str = "") -> None:
        self.notes.append(Note(reason, line, " ".join(text.split())[:QUOTE_MAX_CHARS]))


@dataclass(frozen=True)
class NoteType:
    cloze: bool
    fields: int
    templates: int
    # Image Occlusion: not imported (D-91).
    occlusion: bool

    @property
    def standard(self) -> bool:
        """Basic, with the answer typed, reversed, or optionally reversed."""
        return self.cloze or (self.fields, self.templates) in {(2, 1), (2, 2), (3, 2)}


@dataclass(frozen=True)
class AnkiCollection:
    """What a package holds, as the store read it."""

    types: dict[int, NoteType]
    decks: dict[int, str]
    # (note, deck, ordinal), in the order of the cards.
    cards: list[tuple[int, int, int]]
    # (note, note type, fields, tags), in the order of the notes.
    notes: list[tuple[int, int, str, str]]


def read_anki(
    collection: AnkiCollection,
    *,
    limits: Limits,
    out_of_time: Callable[[], bool] = lambda: False,
) -> AnkiReading:
    """`out_of_time`: asked before each note, the reading is refused once it says yes (#47)."""
    types, decks = collection.types, collection.decks
    by_note: dict[int, tuple[int, set[int]]] = {}
    for note_id, deck_id, ordinal in collection.cards:
        _, ordinals = by_note.setdefault(note_id, (deck_id, set()))
        ordinals.add(ordinal)
    reading = AnkiReading()
    told: set[int] = set()
    for line, (note_id, type_id, fields, tags) in enumerate(collection.notes, start=1):
        if out_of_time():
            raise AnkiRefused("anki_too_slow")
        note_type = types.get(type_id)
        if note_id not in by_note or note_type is None:
            continue
        deck_id, ordinals = by_note[note_id]
        values = fields.split(FIELD_SEPARATOR)
        if note_type.occlusion:
            reading.note(Reason.IMAGE_OCCLUSION, line, _quote(values[0]))
            continue
        if not note_type.standard and type_id not in told:
            told.add(type_id)
            reading.note(Reason.CUSTOM_NOTE_TYPE, line, _quote(values[0]))
        kind = (
            Kind.CLOZE
            if note_type.cloze
            else Kind.BOTH_WAYS
            if 1 in ordinals and note_type.templates == 2
            else Kind.ONE_WAY
        )
        _add(reading, line, kind, values, tags, decks.get(deck_id, ""), limits)
    return reading


def _add(
    reading: AnkiReading,
    line: int,
    kind: Kind,
    values: list[str],
    tags: str,
    deck: str,
    limits: Limits,
) -> None:
    raw = [*values, "", ""][:2]
    if any(MEDIA.search(value) for value in raw):
        reading.note(Reason.MEDIA_LEFT_OUT, line, _quote(raw[0]))
    faces = [MEDIA.sub("", value) for value in raw]
    for value, reason in zip(faces, (Reason.FRONT_TOO_LONG, Reason.BACK_TOO_LONG), strict=True):
        if len(value) > limits.card_chars * MARKUP_RATIO:
            reading.note(reason, line, _quote(faces[0]))
            return
    front, back = (_text(value) for value in faces)
    try:
        content = Content(
            kind,
            clean_front(kind, front, max_chars=limits.card_chars),
            clean_back(kind, back, max_chars=limits.card_chars),
        )
    except NoHole:
        reading.note(Reason.NO_HOLE, line, front)
        return
    except TextRefused as refused:
        face = "front" if not front.strip() or len(front) > limits.card_chars else "back"
        reading.note(Reason(f"{face}_{refused.problem}"), line, front or back)
        return
    labels, too_long = clean_names(tags.split(), max_chars=limits.label_chars)
    for name in too_long:
        reading.note(Reason.LABEL_TOO_LONG, line, name)
    labels = first_labels(labels, line, limits, reading.note)
    reading.decks[_deck_name(deck, limits)].append(AnkiCard(line, content, tuple(labels)))


def _text(html: str) -> str:
    return to_markdown(html).strip()


def _quote(html: str) -> str:
    """The start of a note, for the report."""
    if len(html) > QUOTE_SOURCE_CHARS:
        html = MEDIA.sub("", html)[:QUOTE_SOURCE_CHARS]
    return _text(html)


def _deck_name(name: str, limits: Limits) -> str:
    name = name.replace(LEVEL_SEPARATOR, "::") or "Anki"
    try:
        return clean_line(name[: limits.name_chars], max_chars=limits.name_chars)
    except TextRefused:
        return "Anki"


def varint_field(message: bytes, number: int) -> int | None:
    """The value of a varint field in a protobuf message; enough for `meta`."""
    at = 0
    while at < len(message):
        key, at = _varint(message, at)
        kind = key & 7
        if kind == 0:
            value, at = _varint(message, at)
            if key >> 3 == number:
                return value
        elif kind == 2:
            size, at = _varint(message, at)
            at += size
        else:
            return None
    return None


def _varint(data: bytes, at: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        if at >= len(data) or shift > 63:
            raise AnkiRefused("anki_unreadable")
        byte = data[at]
        value |= (byte & 0x7F) << shift
        at += 1
        if not byte & 0x80:
            return value, at
        shift += 7
