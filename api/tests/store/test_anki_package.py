"""CA-28, CA-53 and CA-02: Anki packages, read whatever their version, and written back."""

import secrets
import sqlite3
import zipfile
from io import BytesIO

import pytest
from tests.anki_files import BASIC, CLOZE, CUSTOM, OCCLUSION, REVERSED, Note, apkg, collection

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.exports.anki import ExportedCard, build_anki
from learning_app_api.domain.imports.anki import AnkiRefused, read_anki
from learning_app_api.domain.imports.reading import Limits
from learning_app_api.store.anki_package import open_collection, write_package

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
    read = read_anki(open_collection(package, unpacked_max=MB), limits=LIMITS)
    assert read == read_anki(collection(TYPES, DECKS, NOTES), limits=LIMITS)


def test_hostile_or_unknown_packages_are_refused() -> None:
    def refused(content: bytes, most: int = MB) -> str:
        with pytest.raises(AnkiRefused) as refusal:
            open_collection(content, unpacked_max=most)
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
    reading = read_anki(open_collection(written(), unpacked_max=10_000_000), limits=LIMITS)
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
