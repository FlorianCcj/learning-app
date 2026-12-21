"""Anki packages (.apkg): a zip that holds a SQLite collection (D-91), read and written without
the `anki` library, under AGPL. Reading knows the three versions of the format:
`collection.anki2`, `collection.anki21`, and `collection.anki21b` compressed with zstd. The
collection is copied, with a limited size, into a temporary file and opened read only. Writing
uses the old format, `collection.anki21` without compression. What becomes a card, and what a
card becomes, is decided in `domain`."""

import json
import sqlite3
import tempfile
import time
import zipfile
from collections import defaultdict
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
MALFORMED = (ValueError, KeyError, TypeError, AttributeError, RecursionError)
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
    with tempfile.TemporaryDirectory() as folder:
        database = Path(folder) / "collection"
        database.write_bytes(_collection(content, unpacked_max))
        connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
        deadline = time.monotonic() + max_seconds

        def out_of_time() -> bool:
            return time.monotonic() > deadline

        connection.set_progress_handler(out_of_time, PROGRESS_STEPS)
        try:
            connection.execute("PRAGMA trusted_schema = OFF")
            connection.create_collation("unicase", _unicase)
            return _read(connection, max_cards)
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
        version = varint_field(package.read("meta"), 1)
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


def _unicase(a: str, b: str) -> int:
    a, b = a.casefold(), b.casefold()
    return (a > b) - (a < b)


def _read(connection: sqlite3.Connection, max_cards: int | None) -> AnkiCollection:
    tables = {
        name
        for (name,) in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    latest = "notetypes" in tables
    read = {"cards", "notes"} | (
        {"notetypes", "fields", "templates", "decks"} if latest else {"col"}
    )
    if not read <= tables:  # a view could run for as long as it likes
        raise AnkiRefused("anki_unreadable")
    if max_cards is not None:
        (count,) = connection.execute("SELECT count(*) FROM notes").fetchone()
        if count > max_cards:
            raise AnkiRefused("too_many_cards")
    if latest:
        types, decks = _latest_types(connection), _latest_decks(connection)
    else:
        types, decks = _legacy_types_and_decks(connection)
    cards = _cards(connection)
    # Always text, empty when missing: a malformed note is refused by `domain`, never a 500 (#38).
    notes = list(
        connection.execute(
            "SELECT id, mid, coalesce(CAST(flds AS TEXT), ''), coalesce(CAST(tags AS TEXT), '')"
            " FROM notes ORDER BY id"
        )
    )
    return AnkiCollection(types, decks, cards, notes)


def _cards(connection: sqlite3.Connection) -> list[tuple[int, int, int]]:
    """One line per note, two when it has a back card: all that `domain` uses. The deck is that
    of its first card, numbered within the note by a window: an aggregate would not say which
    card it comes from (#39). At most two lines per note, so bounded by the notes counted
    before (#31)."""
    cards = []
    for note, deck, back in connection.execute(
        "SELECT nid, did, back FROM ("
        " SELECT nid, did, id, row_number() OVER (PARTITION BY nid ORDER BY id) AS rank,"
        " max(ord = 1) OVER (PARTITION BY nid) AS back"
        " FROM cards WHERE nid IN (SELECT id FROM notes)"
        ") WHERE rank = 1 ORDER BY id"
    ):
        cards += [(note, deck, 0), (note, deck, 1)] if back else [(note, deck, 0)]
    return cards


def _legacy_types_and_decks(
    connection: sqlite3.Connection,
) -> tuple[dict[int, NoteType], dict[int, str]]:
    models, decks = connection.execute("SELECT models, decks FROM col").fetchone()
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
    names = {int(deck["id"]): deck["name"] for deck in json.loads(decks).values()}
    return types, names


def _latest_types(connection: sqlite3.Connection) -> dict[int, NoteType]:
    """The kind of a note type lies in a protobuf: field 1 of its config, 1 for cloze."""
    fields = dict(connection.execute("SELECT ntid, count(*) FROM fields GROUP BY ntid"))
    templates: dict[int, list[bytes]] = defaultdict(list)
    for type_id, config in connection.execute("SELECT ntid, config FROM templates"):
        templates[type_id].append(bytes(config or b""))
    types = {}
    for type_id, config in connection.execute("SELECT id, config FROM notetypes"):
        formats = b"".join(templates[type_id])
        types[type_id] = NoteType(
            cloze=varint_field(bytes(config or b""), 1) == 1,
            fields=fields.get(type_id, 0),
            templates=len(templates[type_id]),
            occlusion=b"image-occlusion" in formats,
        )
    return types


def _latest_decks(connection: sqlite3.Connection) -> dict[int, str]:
    return dict(connection.execute("SELECT id, name FROM decks"))
