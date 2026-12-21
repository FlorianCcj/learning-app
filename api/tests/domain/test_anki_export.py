"""CA-53 and CA-02: what we write, our own reader reads back. The real Anki is checked by hand."""

import sqlite3
import zipfile
from io import BytesIO

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.exports.anki import ExportedCard, to_html, write_anki
from learning_app_api.domain.imports.anki import read_anki
from learning_app_api.domain.imports.reading import Limits

CARDS = [
    ExportedCard(Content(Kind.ONE_WAY, "**Hund**", "chien"), ("animaux", "mot allemand")),
    ExportedCard(Content(Kind.BOTH_WAYS, "Katze", "chat\nféminin : die")),
    ExportedCard(Content(Kind.CLOZE, "{{c1::Berlin}} et {{c2::Bonn}}", "Depuis *1990*")),
    ExportedCard(Content(Kind.ONE_WAY, "a < b & `code`", "vrai")),
]


def test_read_back_the_same_cards() -> None:
    package = write_anki("Allemand", CARDS, now_seconds=1_800_000_000)
    reading = read_anki(package, limits=Limits(100, 10_000), unpacked_max=10_000_000)
    assert list(reading.decks) == ["Allemand"]
    assert [card.content for card in reading.decks["Allemand"]] == [c.content for c in CARDS]
    assert reading.decks["Allemand"][0].labels == ("animaux", "mot_allemand")
    assert reading.notes == []


def test_one_anki_card_per_part_in_the_old_format() -> None:
    package = write_anki("Allemand", CARDS, now_seconds=1_800_000_000)
    with zipfile.ZipFile(BytesIO(package)) as archive:
        assert sorted(archive.namelist()) == ["collection.anki21", "media"]
        data = archive.read("collection.anki21")
    connection = sqlite3.connect(":memory:")
    connection.deserialize(data)
    ordinals = connection.execute("SELECT nid, ord FROM cards ORDER BY nid, ord").fetchall()
    assert [ordinal for _, ordinal in ordinals] == [0, 0, 1, 0, 1, 0]
    assert connection.execute("SELECT ver FROM col").fetchone() == (11,)


def test_markdown_becomes_simple_html() -> None:
    assert to_html("**a** *b* `<c>`\nd") == "<b>a</b> <i>b</i> <code>&lt;c&gt;</code><br>d"
