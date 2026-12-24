"""Anki packages (.apkg): a zip that holds a SQLite collection (D-91), read and written without
the `anki` library, under AGPL. Reading knows the three versions of the format:
`collection.anki2`, `collection.anki21`, and `collection.anki21b` compressed with zstd. The
collection is copied, with a limited size, into a temporary file and opened read only. Writing
uses the old format, `collection.anki21` without compression. What becomes a card, and what a
card becomes, is decided in `domain`."""

import json
import sqlite3
import struct
import tempfile
import time
import zipfile
import zlib
from collections import defaultdict
from collections.abc import Iterator
from compression import zstd
from io import BytesIO
from pathlib import Path

from learning_app_api.domain.exports.anki import AnkiExport
from learning_app_api.domain.imports.anki import (
    AnkiCollection,
    AnkiRefused,
    NoteType,
    varint_field,
)

# How often, in SQLite steps, the reading checks that it still has time (#26).
PROGRESS_STEPS = 1_000
# The note types and decks of a legacy collection are JSON, read in memory at once: a generous
# bound, kept here as no instance has a reason to change it (#31).
DESCRIPTION_MAX_CHARS = 20_000_000
# What a malformed collection raises while it is read: refused with a code, never a 500 (#31).
MALFORMED = (ValueError, KeyError, TypeError, AttributeError, RecursionError, OverflowError)
# What a damaged, encrypted or unknown archive raises (#47).
DAMAGED = (
    zipfile.BadZipFile,
    zlib.error,
    struct.error,
    EOFError,
    NotImplementedError,
    RuntimeError,
    OSError,
    ValueError,
    OverflowError,
)
# The only ones that Anki uses. Python unpacks the others without a limit (#47).
COMPRESSIONS = {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}
# How many decks, note types, templates and fields: a row of a few bytes takes far more once read,
# and nobody has as many (#47).
DESCRIPTION_MAX_ROWS = 100_000
# The cards are sorted, on the disk when there are many: a hundred for each note allowed (#47).
CARDS_PER_NOTE = 100
# `meta` holds one number.
META_MAX_BYTES = 1_000
LATEST = "collection.anki21b"
LEGACY_2 = "collection.anki21"
LEGACY_1 = "collection.anki2"
# What `meta` says, from `proto/anki/import_export.proto`.
VERSIONS = {1: LEGACY_1, 2: LEGACY_2, 3: LATEST}
CHUNK = 1 << 16

SCHEMA_11 = """
CREATE TABLE col (
    id integer PRIMARY KEY, crt integer NOT NULL, mod integer NOT NULL, scm integer NOT NULL,
    ver integer NOT NULL, dty integer NOT NULL, usn integer NOT NULL, ls integer NOT NULL,
    conf text NOT NULL, models text NOT NULL, decks text NOT NULL, dconf text NOT NULL,
    tags text NOT NULL
);
CREATE TABLE notes (
    id integer PRIMARY KEY, guid text NOT NULL, mid integer NOT NULL, mod integer NOT NULL,
    usn integer NOT NULL, tags text NOT NULL, flds text NOT NULL, sfld integer NOT NULL,
    csum integer NOT NULL, flags integer NOT NULL, data text NOT NULL
);
CREATE TABLE cards (
    id integer PRIMARY KEY, nid integer NOT NULL, did integer NOT NULL, ord integer NOT NULL,
    mod integer NOT NULL, usn integer NOT NULL, type integer NOT NULL, queue integer NOT NULL,
    due integer NOT NULL, ivl integer NOT NULL, factor integer NOT NULL, reps integer NOT NULL,
    lapses integer NOT NULL, left integer NOT NULL, odue integer NOT NULL,
    odid integer NOT NULL, flags integer NOT NULL, data text NOT NULL
);
CREATE TABLE revlog (
    id integer PRIMARY KEY, cid integer NOT NULL, usn integer NOT NULL, ease integer NOT NULL,
    ivl integer NOT NULL, lastIvl integer NOT NULL, factor integer NOT NULL,
    time integer NOT NULL, type integer NOT NULL
);
CREATE TABLE graves (usn integer NOT NULL, oid integer NOT NULL, type integer NOT NULL);
CREATE INDEX ix_notes_usn ON notes (usn);
CREATE INDEX ix_cards_usn ON cards (usn);
CREATE INDEX ix_revlog_usn ON revlog (usn);
CREATE INDEX ix_cards_nid ON cards (nid);
CREATE INDEX ix_cards_sched ON cards (did, queue, due);
CREATE INDEX ix_revlog_cid ON revlog (cid);
CREATE INDEX ix_notes_csum ON notes (csum);
"""


def open_collection(
    content: bytes, *, unpacked_max: int, max_seconds: float, max_cards: int | None = None
) -> AnkiCollection:
    """The collection comes from the person who imports it: only its tables are read, its
    schema runs no function that is not harmless, and the reading stops after `max_seconds`
    (#26). One note gives one card at most: past `max_cards` notes, nothing is loaded (#31)."""
    data = _collection(content, unpacked_max)
    with tempfile.TemporaryDirectory() as folder:
        database = Path(folder) / "collection"
        database.write_bytes(data)
        connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
        deadline = time.monotonic() + max_seconds

        def out_of_time() -> bool:
            return time.monotonic() > deadline

        connection.set_progress_handler(out_of_time, PROGRESS_STEPS)
        try:
            connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, len(data))
            connection.execute("PRAGMA trusted_schema = OFF")
            connection.create_collation("unicase", _unicase)
            return _read(_Bounded(connection, len(data)), max_cards)
        except AnkiRefused:
            raise
        except sqlite3.DatabaseError:
            # Its own code, so that the person and whoever looks at the logs know why.
            raise AnkiRefused("anki_too_slow" if out_of_time() else "anki_unreadable") from None
        except MALFORMED:
            raise AnkiRefused("anki_unreadable") from None
        finally:
            connection.close()


def write_package(export: AnkiExport) -> bytes:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / LEGACY_2
        connection = sqlite3.connect(path)
        try:
            connection.executescript(SCHEMA_11)
            connection.execute(
                "INSERT INTO col VALUES (1, ?, ?, ?, ?, 0, 0, 0, ?, ?, ?, ?, ?)", export.col
            )
            connection.executemany(
                "INSERT INTO notes VALUES (?, ?, ?, ?, 0, ?, ?, ?, ?, 0, '')", export.notes
            )
            connection.executemany(
                "INSERT INTO cards VALUES (?, ?, ?, ?, ?, 0, 0, 0, ?, 0, 0, 0, 0, 0, 0, 0, 0, '')",
                export.cards,
            )
            connection.commit()
        finally:
            connection.close()
        data = path.read_bytes()
    out = BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr(LEGACY_2, data)
        package.writestr("media", "{}")
    return out.getvalue()


class _Bounded:
    """Reads a collection without ever giving more text than its file holds: a table can be made
    to answer far more than what it stores (#47)."""

    def __init__(self, connection: sqlite3.Connection, most: int) -> None:
        self._connection = connection
        self._left = most

    def described(self, sql: str) -> Iterator[tuple]:
        """What describes the notes: a number of rows as well."""
        for count, row in enumerate(self.rows(sql), start=1):
            if count > DESCRIPTION_MAX_ROWS:
                raise AnkiRefused("anki_too_big")
            yield row

    def rows(self, sql: str) -> Iterator[tuple]:
        for row in self._connection.execute(sql):
            self._left -= sum(len(value) for value in row if isinstance(value, str | bytes))
            if self._left < 0:
                raise AnkiRefused("anki_too_big")
            yield row


def _collection(content: bytes, unpacked_max: int) -> bytes:
    try:
        with zipfile.ZipFile(BytesIO(content)) as package:
            name = _version(package, set(package.namelist()))
            data = _unpacked(package, name, unpacked_max)
    except AnkiRefused:
        raise
    except DAMAGED:
        raise AnkiRefused("anki_unreadable") from None
    if name == LATEST:
        return _unzstd(data, unpacked_max)
    return data


def _version(package: zipfile.ZipFile, names: set[str]) -> str:
    """By `meta` when there is one; otherwise by the collection present. A recent file also
    holds an `anki2` that only asks to update Anki: it is read only when alone."""
    if "meta" in names:
        version = varint_field(_unpacked(package, "meta", META_MAX_BYTES, "anki_unreadable"), 1)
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


def _unpacked(
    package: zipfile.ZipFile, name: str, most: int, too_big: str = "anki_too_big"
) -> bytes:
    """Never more than `most`, whatever the archive claims."""
    if package.getinfo(name).compress_type not in COMPRESSIONS:
        raise AnkiRefused("anki_unreadable")
    out = bytearray()
    with package.open(name) as member:
        while chunk := member.read(CHUNK):
            out += chunk
            if len(out) > most:
                raise AnkiRefused(too_big)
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


def _unicase(a: str, b: str) -> int:
    a, b = a.casefold(), b.casefold()
    return (a > b) - (a < b)


def _read(collection: _Bounded, max_cards: int | None) -> AnkiCollection:
    tables = {
        name
        for (name,) in collection.described("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    latest = "notetypes" in tables
    read = {"cards", "notes"} | (
        {"notetypes", "fields", "templates", "decks"} if latest else {"col"}
    )
    if not read <= tables:  # a view could run for as long as it likes
        raise AnkiRefused("anki_unreadable")
    if max_cards is not None:
        ((count,),) = collection.rows("SELECT count(*) FROM notes")
        if count > max_cards:
            raise AnkiRefused("too_many_cards")
        ((count,),) = collection.rows("SELECT count(*) FROM cards")
        if count > max_cards * CARDS_PER_NOTE:
            raise AnkiRefused("anki_too_big")
    if latest:
        types, decks = _latest_types(collection), _latest_decks(collection)
    else:
        types, decks = _legacy_types_and_decks(collection)
    cards = _cards(collection)
    # Always text, empty when missing: a malformed note is refused by `domain`, never a 500 (#38).
    # Sorted here: SQLite would first write them all, bounded or not, to a file (#47).
    notes = sorted(
        collection.rows(
            "SELECT id, mid, coalesce(CAST(flds AS TEXT), ''), coalesce(CAST(tags AS TEXT), '')"
            " FROM notes"
        ),
        key=lambda note: note[0],
    )
    return AnkiCollection(types, decks, cards, notes)


def _cards(collection: _Bounded) -> list[tuple[int, int, int]]:
    """One line per note, two when it has a back card: all that `domain` uses. The deck is that
    of its first card, numbered within the note by a window: an aggregate would not say which
    card it comes from (#39). At most two lines per note, so bounded by the notes counted
    before (#31). Read as numbers, whatever the file stores: SQLite sorts them all (#47)."""
    cards = []
    for note, deck, back in collection.rows(
        "WITH numbers AS ("
        " SELECT CAST(id AS INTEGER) AS card, CAST(nid AS INTEGER) AS note,"
        " CAST(did AS INTEGER) AS deck, ord = 1 AS back"
        " FROM cards WHERE nid IN (SELECT id FROM notes)"
        "), ranked AS ("
        " SELECT note, deck, card, row_number() OVER (PARTITION BY note ORDER BY card) AS rank,"
        " max(back) OVER (PARTITION BY note) AS back FROM numbers"
        ") SELECT note, deck, back FROM ranked WHERE rank = 1 ORDER BY card"
    ):
        cards += [(note, deck, 0), (note, deck, 1)] if back else [(note, deck, 0)]
    return cards


def _legacy_types_and_decks(
    collection: _Bounded,
) -> tuple[dict[int, NoteType], dict[int, str]]:
    models, decks = next(collection.rows("SELECT models, decks FROM col"), (None, None))
    if len(models) > DESCRIPTION_MAX_CHARS or len(decks) > DESCRIPTION_MAX_CHARS:
        raise AnkiRefused("anki_unreadable")
    types = {}
    for model in json.loads(models).values():
        templates = model.get("tmpls", [])
        formats = " ".join(t.get("qfmt", "") + t.get("afmt", "") for t in templates)
        types[int(model["id"])] = NoteType(
            cloze=model.get("type") == 1,
            fields=len(model.get("flds", [])),
            templates=len(templates),
            occlusion="image-occlusion" in formats,
        )
    names = {int(deck["id"]): _name(deck["name"]) for deck in json.loads(decks).values()}
    return types, names


def _latest_types(collection: _Bounded) -> dict[int, NoteType]:
    """The kind of a note type lies in a protobuf: field 1 of its config, 1 for cloze."""
    fields = dict(collection.described("SELECT ntid, count(*) FROM fields GROUP BY ntid"))
    templates: dict[int, list[bytes]] = defaultdict(list)
    for type_id, config in collection.described("SELECT ntid, config FROM templates"):
        templates[type_id].append(_blob(config))
    types = {}
    for type_id, config in collection.described("SELECT id, config FROM notetypes"):
        formats = b"".join(templates[type_id])
        types[type_id] = NoteType(
            cloze=varint_field(_blob(config), 1) == 1,
            fields=fields.get(type_id, 0),
            templates=len(templates[type_id]),
            occlusion=b"image-occlusion" in formats,
        )
    return types


def _latest_decks(collection: _Bounded) -> dict[int, str]:
    return {deck: _name(name) for deck, name in collection.described("SELECT id, name FROM decks")}


def _name(value: object) -> str:
    """Empty when it is not text: `domain` then gives one (#47)."""
    return value if isinstance(value, str) else ""


def _blob(value: object) -> bytes:
    """`bytes(5)` would make five of them: a number is no config (#47)."""
    return value if isinstance(value, bytes) else b""
