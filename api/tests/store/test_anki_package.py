"""CA-28, CA-53 and CA-02: Anki packages, read whatever their version, and written back."""

import secrets
import sqlite3
import tempfile
import time
import tracemalloc
import zipfile
from compression import zstd
from io import BytesIO
from pathlib import Path

import pytest
from tests.anki_files import BASIC, CLOZE, CUSTOM, OCCLUSION, REVERSED, Note, apkg, collection

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.exports.anki import ExportedCard, build_anki
from learning_app_api.domain.imports.anki import AnkiRefused, read_anki
from learning_app_api.domain.imports.reading import Limits
from learning_app_api.store.anki_package import LATEST, open_collection, write_package

LIMITS = Limits(name_chars=100, card_chars=10_000)
MB = 1_000_000
TYPES = [BASIC, REVERSED, CLOZE, CUSTOM, OCCLUSION]
DECKS = {1: "Default", 10: "Langues", 11: "Langues::Allemand"}
NOTES = [
    Note(BASIC.id, ["<b>Hund</b>", "chien"], 11, tags="vocabulaire animaux"),
    Note(REVERSED.id, ["Katze", "chat"], 11, cards=(0, 1)),
    Note(CLOZE.id, ["Berlin est la capitale de {{c1::l'Allemagne}}", "Depuis 1990"], 10),
    Note(BASIC.id, ['<img src="chat.jpg">', "chat"], 10),
    Note(CUSTOM.id, ["Un", "Deux", "Trois", "Quatre"], 10),
    Note(OCCLUSION.id, ["{{c1::image-occlusion:rect:left=.1}}", '<img src="carte.png">'], 10),
]
CARDS = [
    ExportedCard(Content(Kind.ONE_WAY, "**Hund**", "chien"), ("animaux", "mot allemand")),
    ExportedCard(Content(Kind.BOTH_WAYS, "Katze", "chat\nféminin : die")),
    ExportedCard(Content(Kind.CLOZE, "{{c1::Berlin}} et {{c2::Bonn}}", "Depuis *1990*")),
    ExportedCard(Content(Kind.ONE_WAY, "a < b & `code`", "vrai")),
]


@pytest.mark.parametrize("version", ["latest", "legacy_1", "legacy_2"])
def test_every_version_gives_what_the_package_holds(version: str) -> None:
    """CA-28: the same reading as the content put in, whatever the format."""
    package = apkg(TYPES, DECKS, NOTES, version=version)
    read = read_anki(open_collection(package, unpacked_max=MB, max_seconds=10), limits=LIMITS)
    assert read == read_anki(collection(TYPES, DECKS, NOTES), limits=LIMITS)


def test_hostile_or_unknown_packages_are_refused() -> None:
    def refused(content: bytes, most: int = MB) -> str:
        with pytest.raises(AnkiRefused) as refusal:
            open_collection(content, unpacked_max=most, max_seconds=10)
        return refusal.value.code

    assert refused(b"not a zip") == "anki_unreadable"
    assert refused(apkg(TYPES, DECKS, NOTES), most=1_000) == "anki_too_big"
    assert refused(apkg(TYPES, DECKS, NOTES, version="legacy_2"), most=1_000) == "anki_too_big"

    def package(**members: bytes) -> bytes:
        out = BytesIO()
        with zipfile.ZipFile(out, "w") as archive:
            for name, data in members.items():
                archive.writestr(name.replace("_", "."), data)
        return out.getvalue()

    assert refused(package(meta=b"\x08\x07")) == "anki_version_unknown"
    assert refused(package(collection_anki21=b"not sqlite")) == "anki_unreadable"
    assert refused(package(other=b"")) == "anki_unreadable"


def written() -> bytes:
    return write_package(
        build_anki("Allemand", CARDS, now_seconds=1_800_000_000, guid=lambda: secrets.token_hex(4))
    )


def test_read_back_the_same_cards() -> None:
    """CA-53, CA-02: what we write, our own reader reads back. The real Anki is checked by hand."""
    reading = read_anki(
        open_collection(written(), unpacked_max=10_000_000, max_seconds=10), limits=LIMITS
    )
    assert list(reading.decks) == ["Allemand"]
    assert [card.content for card in reading.decks["Allemand"]] == [c.content for c in CARDS]
    assert reading.decks["Allemand"][0].labels == ("animaux", "mot_allemand")
    assert reading.notes == []


def test_one_anki_card_per_part_in_the_old_format() -> None:
    with zipfile.ZipFile(BytesIO(written())) as archive:
        assert sorted(archive.namelist()) == ["collection.anki21", "media"]
        data = archive.read("collection.anki21")
    connection = sqlite3.connect(":memory:")
    connection.deserialize(data)
    ordinals = connection.execute("SELECT nid, ord FROM cards ORDER BY nid, ord").fetchall()
    assert [ordinal for _, ordinal in ordinals] == [0, 0, 1, 0, 1, 0]
    assert connection.execute("SELECT ver FROM col").fetchone() == (11,)


def _changed(package: bytes, sql: str) -> bytes:
    """The same package, its collection changed by `sql`."""
    with zipfile.ZipFile(BytesIO(package)) as source:
        latest = LATEST in source.namelist()
        data = source.read(LATEST if latest else "collection.anki21")
        data = zstd.decompress(data) if latest else data
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "collection"
        path.write_bytes(data)
        connection = sqlite3.connect(path)
        connection.executescript(sql)
        connection.close()
        data = path.read_bytes()
    out = BytesIO()
    with zipfile.ZipFile(out, "w") as changed:
        changed.writestr(
            LATEST if latest else "collection.anki21", zstd.compress(data) if latest else data
        )
        changed.writestr("media", b"{}")
    return out.getvalue()


SLOW_VIEW = """
DROP TABLE cards;
CREATE VIEW cards AS
WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r WHERE n < 300000000)
SELECT n AS nid, 1 AS did, 0 AS ord, n AS id FROM r WHERE n = 300000000;
"""


def test_only_real_tables_are_read() -> None:
    """#26: a view in place of a table could run for as long as it likes."""
    package = _changed(apkg(TYPES, DECKS, NOTES, version="legacy_2"), SLOW_VIEW)
    start = time.perf_counter()
    with pytest.raises(AnkiRefused, match="anki_unreadable"):
        open_collection(package, unpacked_max=MB, max_seconds=10)
    assert time.perf_counter() - start < 1.0


def test_reading_a_collection_has_a_time_limit() -> None:
    """#26: past the time given, the reading stops."""
    many = [Note(BASIC.id, [f"recto {n}", "verso"], 10) for n in range(2_000)]
    package = apkg(TYPES, DECKS, many, version="legacy_2")
    with pytest.raises(AnkiRefused, match="anki_too_slow"):
        open_collection(package, unpacked_max=MB, max_seconds=0)


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE col SET models = 'not json';",
        "UPDATE col SET models = '[]';",
        """UPDATE col SET models = '{"1": {"name": "sans id"}}';""",
        "UPDATE col SET decks = '{\"1\": 5}';",
    ],
)
def test_a_malformed_collection_is_refused_with_a_code(sql: str) -> None:
    """#31: never an answer without code."""
    package = _changed(apkg(TYPES, DECKS, NOTES, version="legacy_2"), sql)
    with pytest.raises(AnkiRefused, match="anki_unreadable"):
        open_collection(package, unpacked_max=MB, max_seconds=10)


def test_too_many_notes_are_refused_before_being_read() -> None:
    """#31: one note gives one card at most; counted before anything is loaded."""
    package = apkg(TYPES, DECKS, NOTES, version="legacy_2")
    with pytest.raises(AnkiRefused, match="too_many_cards"):
        open_collection(package, unpacked_max=MB, max_seconds=10, max_cards=len(NOTES) - 1)
    assert open_collection(package, unpacked_max=MB, max_seconds=10, max_cards=len(NOTES))


def test_an_oversized_description_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """#31: the note types and decks are read with a limited size."""
    monkeypatch.setattr("learning_app_api.store.anki_package.DESCRIPTION_MAX_CHARS", 10)
    package = apkg(TYPES, DECKS, NOTES, version="legacy_2")
    with pytest.raises(AnkiRefused, match="anki_unreadable"):
        open_collection(package, unpacked_max=MB, max_seconds=10)


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE notes SET flds = NULL;",
        "UPDATE notes SET tags = NULL;",
        "UPDATE notes SET flds = 1;",
    ],
)
def test_a_note_without_text_is_read_as_empty(sql: str) -> None:
    """#38: never an answer without code; the note is read as text, empty when it has none."""
    package = _changed(apkg(TYPES, DECKS, NOTES, version="legacy_2"), sql)
    read_anki(open_collection(package, unpacked_max=MB, max_seconds=10), limits=LIMITS)


def test_a_note_goes_to_the_deck_of_its_first_card() -> None:
    """#39: its back card moved to another deck in Anki, the note stays with its front."""
    note = Note(REVERSED.id, ["Katze", "chat"], 11, cards=(0, 1))
    package = _changed(
        apkg(TYPES, DECKS, [note], version="legacy_2"), "UPDATE cards SET did = 10 WHERE ord = 1;"
    )
    collection = open_collection(package, unpacked_max=MB, max_seconds=10)
    assert {deck for _, deck, _ in collection.cards} == {11}
    assert read_anki(collection, limits=LIMITS).decks.keys() == {"Langues::Allemand"}


def _damaged(kind: str) -> bytes:
    """A package whose archive cannot be read as it says."""
    if kind == "impossible place":
        out = BytesIO()
        with zipfile.ZipFile(out, "w") as archive:
            archive.writestr("collection.anki21", b"")
            archive.getinfo("collection.anki21").header_offset = 2**64 - 1
        return out.getvalue()
    package = bytearray(apkg(TYPES, DECKS, NOTES, version="legacy_2"))
    directory = package.find(b"PK\x01\x02")
    if kind == "wrong sum":
        package[14] ^= 0xFF
        package[directory + 16] ^= 0xFF
    elif kind == "encrypted":
        package[6] |= 1
        package[directory + 8] |= 1
    elif kind == "unknown compression":
        package[8] = package[directory + 10] = 99
    else:
        package = package[: len(package) // 3] + package[directory:]
    return bytes(package)


@pytest.mark.parametrize(
    "kind", ["wrong sum", "encrypted", "unknown compression", "cut", "impossible place"]
)
def test_a_damaged_archive_is_refused_with_a_code(kind: str) -> None:
    """#47: never an answer without code."""
    with pytest.raises(AnkiRefused, match="anki_unreadable"):
        open_collection(_damaged(kind), unpacked_max=MB, max_seconds=10)


@pytest.mark.parametrize(
    ("name", "compression"),
    [
        ("meta", zipfile.ZIP_DEFLATED),
        ("collection.anki2", zipfile.ZIP_BZIP2),
        ("collection.anki2", zipfile.ZIP_LZMA),
        ("collection.anki2", zipfile.ZIP_ZSTANDARD),
    ],
)
def test_every_member_of_the_archive_is_read_with_a_limit(name: str, compression: int) -> None:
    """#47: `meta` included. Anki only uses the plain compression of zip archives: with the others,
    Python unpacks without a limit."""
    out = BytesIO()
    with zipfile.ZipFile(out, "w", compression) as archive:
        archive.writestr(name, bytes(60 * MB))
    tracemalloc.start()
    try:
        with pytest.raises(AnkiRefused, match="anki_unreadable"):
            open_collection(out.getvalue(), unpacked_max=50 * MB, max_seconds=10)
        assert tracemalloc.get_traced_memory()[1] < 5 * MB
    finally:
        tracemalloc.stop()


ENDLESS_NOTES = """
DROP TABLE notes;
CREATE TABLE notes (id INTEGER PRIMARY KEY, mid INTEGER, tags TEXT);
WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r WHERE n < 100)
INSERT INTO notes (id, mid) SELECT n, 1 FROM r;
ALTER TABLE notes ADD COLUMN flds TEXT """


@pytest.mark.parametrize(
    "value",
    [
        "AS (printf('%.*c', 1000000, 'x'));",
        "AS (printf('%.*c', 20000, 'x'));",
        "AS (printf('%.*c', 300000000, 'x'));",
        "DEFAULT '" + "x" * 1_000_000 + "';",
    ],
)
def test_what_is_read_never_takes_more_than_the_collection(value: str) -> None:
    """#47: a column can give, for each note, more than what the file holds. Too long for one
    value, SQLite itself gives nothing."""
    package = _changed(apkg(TYPES, DECKS, NOTES, version="legacy_2"), ENDLESS_NOTES + value)
    tracemalloc.start()
    try:
        notes = open_collection(package, unpacked_max=50 * MB, max_seconds=10).notes
        assert {text for *_, text, _ in notes} == {""}
    except AnkiRefused as refused:
        assert refused.code == "anki_too_big"
    finally:
        most = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    assert most < 10 * MB


def test_a_number_in_place_of_a_config_takes_no_memory() -> None:
    """#47: read as text or bytes only, never as a size."""
    sql = "UPDATE notetypes SET config = 100000000; UPDATE templates SET config = 100000000;"
    package = _changed(apkg(TYPES, DECKS, NOTES), sql)
    tracemalloc.start()
    try:
        types = open_collection(package, unpacked_max=MB, max_seconds=10).types
        assert tracemalloc.get_traced_memory()[1] < 5 * MB
    finally:
        tracemalloc.stop()
    assert not any(kind.cloze for kind in types.values())


@pytest.mark.parametrize("name", ["null", "5", "{}"])
def test_a_deck_without_a_usable_name_is_named_anki(name: str) -> None:
    """#47: never an answer without code."""
    note = Note(BASIC.id, ["Hund", "chien"], 1)
    sql = """UPDATE col SET decks = '{"1": {"id": 1, "name": NAME}}';""".replace("NAME", name)
    package = _changed(apkg(TYPES, DECKS, [note], version="legacy_2"), sql)
    read = read_anki(open_collection(package, unpacked_max=MB, max_seconds=10), limits=LIMITS)
    assert list(read.decks) == ["Anki"]


@pytest.mark.parametrize("table", ["decks", "notetypes", "templates", "fields"])
def test_a_table_of_descriptions_has_a_number_of_rows(
    monkeypatch: pytest.MonkeyPatch, table: str
) -> None:
    """#47: a row of a few bytes takes far more once read."""
    monkeypatch.setattr("learning_app_api.store.anki_package.DESCRIPTION_MAX_ROWS", 50)
    key = "id" if table in {"decks", "notetypes"} else "ntid"
    sql = """
    DROP TABLE TARGET;
    CREATE TABLE TARGET (KEY INTEGER, name TEXT, config BLOB);
    WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM r WHERE n < ROWS)
    INSERT INTO TARGET (KEY) SELECT n FROM r;
    """.replace("TARGET", table).replace("KEY", key)
    source = apkg(TYPES, DECKS, NOTES)
    open_collection(_changed(source, sql.replace("ROWS", "50")), unpacked_max=MB, max_seconds=10)
    with pytest.raises(AnkiRefused, match="anki_too_big"):
        open_collection(
            _changed(source, sql.replace("ROWS", "51")), unpacked_max=MB, max_seconds=10
        )


def test_the_cards_are_counted_before_they_are_sorted(monkeypatch: pytest.MonkeyPatch) -> None:
    """#47: sorting them takes room on the disk."""
    monkeypatch.setattr("learning_app_api.store.anki_package.CARDS_PER_NOTE", 1)
    package = apkg([REVERSED], DECKS, [Note(REVERSED.id, ["Hund", "chien"], 1, cards=(0, 1))])
    open_collection(package, unpacked_max=MB, max_seconds=10, max_cards=2)
    with pytest.raises(AnkiRefused, match="anki_too_big"):
        open_collection(package, unpacked_max=MB, max_seconds=10, max_cards=1)


def test_the_numbers_of_a_card_are_read_as_numbers() -> None:
    """#47: whatever the file puts there."""
    sql = """
    ALTER TABLE cards RENAME TO old;
    CREATE TABLE cards (id, nid, ord, did AS (printf('%.*c', 1000, 'x')));
    INSERT INTO cards (id, nid, ord) SELECT id, nid, ord FROM old;
    """
    package = _changed(apkg(TYPES, DECKS, NOTES), sql)
    cards = open_collection(package, unpacked_max=MB, max_seconds=10).cards
    assert {deck for _, deck, _ in cards} == {0}
