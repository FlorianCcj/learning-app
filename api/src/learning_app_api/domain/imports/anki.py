"""Reads an Anki package (.apkg) without the `anki` library, under AGPL (D-91). Content only:
neither progress, nor images, nor sounds (D-10, D-49). The three versions of the format:
`collection.anki2`, `collection.anki21`, and `collection.anki21b` compressed with zstd. The
collection is a SQLite database: it is copied, with a limited size, into a temporary file and
opened read only. Note types are told apart by their structure, never by their name, which
changes with the language of Anki."""

import json
import re
import sqlite3
import tempfile
import zipfile
from collections import defaultdict
from compression import zstd
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

from learning_app_api.domain.cards.content import Content, Kind, NoHole, clean_back, clean_front
from learning_app_api.domain.cards.text import TextRefused, clean_line
from learning_app_api.domain.imports.reading import QUOTE_MAX_CHARS, Limits, Note, Reason
from learning_app_api.domain.imports.rich_text import to_markdown
from learning_app_api.domain.labels.names import clean_names

LATEST = "collection.anki21b"
LEGACY_2 = "collection.anki21"
LEGACY_1 = "collection.anki2"
# What `meta` says, from `proto/anki/import_export.proto`.
VERSIONS = {1: LEGACY_1, 2: LEGACY_2, 3: LATEST}
FIELD_SEPARATOR = "\x1f"
# In the latest version, the levels of a deck name are kept apart by this character.
LEVEL_SEPARATOR = "\x1f"
MEDIA = re.compile(r"<img\b[^>]*>|\[sound:[^\]]*\]", re.IGNORECASE)
CHUNK = 1 << 16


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
class _NoteType:
    cloze: bool
    fields: int
    templates: int
    # Image Occlusion: not imported (D-91).
    occlusion: bool

    @property
    def standard(self) -> bool:
        """Basic, with the answer typed, reversed, or optionally reversed."""
        return self.cloze or (self.fields, self.templates) in {(2, 1), (2, 2), (3, 2)}


def read_anki(content: bytes, *, limits: Limits, unpacked_max: int) -> AnkiReading:
    with tempfile.TemporaryDirectory() as folder:
        database = Path(folder) / "collection"
        database.write_bytes(_collection(content, unpacked_max))
        connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
        try:
            connection.create_collation("unicase", _unicase)
            return _read(connection, limits)
        except sqlite3.DatabaseError:
            raise AnkiRefused("anki_unreadable") from None
        finally:
            connection.close()


def _collection(content: bytes, unpacked_max: int) -> bytes:
    try:
        package = zipfile.ZipFile(BytesIO(content))
    except zipfile.BadZipFile:
        raise AnkiRefused("anki_unreadable") from None
    with package:
        names = set(package.namelist())
        name = _version(package, names)
        data = _unpacked(package, name, unpacked_max)
    if name == LATEST:
        return _unzstd(data, unpacked_max)
    return data


def _version(package: zipfile.ZipFile, names: set[str]) -> str:
    """By `meta` when there is one; otherwise by the collection present. A recent file also
    holds an `anki2` that only asks to update Anki: it is read only when alone."""
    if "meta" in names:
        version = _varint_field(package.read("meta"), 1)
        if version not in VERSIONS:
            raise AnkiRefused("anki_version_unknown")
        name = VERSIONS[version]
        if name not in names:
            raise AnkiRefused("anki_unreadable")
        return name
    for name in (LATEST, LEGACY_2, LEGACY_1):
        if name in names:
            return name
    raise AnkiRefused("anki_unreadable")


def _unpacked(package: zipfile.ZipFile, name: str, most: int) -> bytes:
    """Never more than `most`, whatever the archive claims."""
    out = bytearray()
    with package.open(name) as member:
        while chunk := member.read(CHUNK):
            out += chunk
            if len(out) > most:
                raise AnkiRefused("anki_too_big")
    return bytes(out)


def _unzstd(data: bytes, most: int) -> bytes:
    decompressor = zstd.ZstdDecompressor()
    try:
        out = decompressor.decompress(data, max_length=most + 1)
    except zstd.ZstdError:
        raise AnkiRefused("anki_unreadable") from None
    if len(out) > most or not decompressor.eof:
        raise AnkiRefused("anki_too_big")
    return out


def _varint_field(message: bytes, number: int) -> int | None:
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


def _unicase(a: str, b: str) -> int:
    a, b = a.casefold(), b.casefold()
    return (a > b) - (a < b)


def _tables(connection: sqlite3.Connection) -> set[str]:
    rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    return {name for (name,) in rows}


def _read(connection: sqlite3.Connection, limits: Limits) -> AnkiReading:
    if "notetypes" in _tables(connection):
        types, decks = _latest_types(connection), _latest_decks(connection)
    else:
        types, decks = _legacy_types_and_decks(connection)
    by_note: dict[int, tuple[int, set[int]]] = {}
    for note_id, deck_id, ordinal in connection.execute(
        "SELECT nid, did, ord FROM cards ORDER BY id"
    ):
        _, ordinals = by_note.setdefault(note_id, (deck_id, set()))
        ordinals.add(ordinal)
    reading = AnkiReading()
    told: set[int] = set()
    rows = connection.execute("SELECT id, mid, flds, tags FROM notes ORDER BY id")
    for line, (note_id, type_id, fields, tags) in enumerate(rows, start=1):
        note_type = types.get(type_id)
        if note_id not in by_note or note_type is None:
            continue
        deck_id, ordinals = by_note[note_id]
        values = fields.split(FIELD_SEPARATOR)
        if note_type.occlusion:
            reading.note(Reason.IMAGE_OCCLUSION, line, _text(values[0]))
            continue
        if not note_type.standard and type_id not in told:
            told.add(type_id)
            reading.note(Reason.CUSTOM_NOTE_TYPE, line, _text(values[0]))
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
        reading.note(Reason.MEDIA_LEFT_OUT, line, _text(raw[0]))
    front, back = (_text(MEDIA.sub("", value)) for value in raw)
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
    reading.decks[_deck_name(deck, limits)].append(AnkiCard(line, content, tuple(labels)))


def _text(html: str) -> str:
    return to_markdown(html).strip()


def _deck_name(name: str, limits: Limits) -> str:
    name = name.replace(LEVEL_SEPARATOR, "::") or "Anki"
    try:
        return clean_line(name[: limits.name_chars], max_chars=limits.name_chars)
    except TextRefused:
        return "Anki"


def _legacy_types_and_decks(
    connection: sqlite3.Connection,
) -> tuple[dict[int, _NoteType], dict[int, str]]:
    models, decks = connection.execute("SELECT models, decks FROM col").fetchone()
    types = {}
    for model in json.loads(models).values():
        templates = model.get("tmpls", [])
        formats = " ".join(t.get("qfmt", "") + t.get("afmt", "") for t in templates)
        types[int(model["id"])] = _NoteType(
            cloze=model.get("type") == 1,
            fields=len(model.get("flds", [])),
            templates=len(templates),
            occlusion="image-occlusion" in formats,
        )
    names = {int(deck["id"]): deck["name"] for deck in json.loads(decks).values()}
    return types, names


def _latest_types(connection: sqlite3.Connection) -> dict[int, _NoteType]:
    """The kind of a note type lies in a protobuf: field 1 of its config, 1 for cloze."""
    fields = dict(connection.execute("SELECT ntid, count(*) FROM fields GROUP BY ntid"))
    templates: dict[int, list[bytes]] = defaultdict(list)
    for type_id, config in connection.execute("SELECT ntid, config FROM templates"):
        templates[type_id].append(bytes(config or b""))
    types = {}
    for type_id, config in connection.execute("SELECT id, config FROM notetypes"):
        formats = b"".join(templates[type_id])
        types[type_id] = _NoteType(
            cloze=_varint_field(bytes(config or b""), 1) == 1,
            fields=fields.get(type_id, 0),
            templates=len(templates[type_id]),
            occlusion=b"image-occlusion" in formats,
        )
    return types


def _latest_decks(connection: sqlite3.Connection) -> dict[int, str]:
    return dict(connection.execute("SELECT id, name FROM decks"))
