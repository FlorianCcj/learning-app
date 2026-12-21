"""CA-28 and CA-02: what an Anki package gives, whatever its version."""

import zipfile
from io import BytesIO

import pytest
from tests.anki_files import BASIC, CLOZE, CUSTOM, OCCLUSION, REVERSED, Note, apkg

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.imports.anki import AnkiRefused, read_anki
from learning_app_api.domain.imports.reading import Limits, Reason

LIMITS = Limits(name_chars=100, card_chars=10_000)
MB = 1_000_000
TYPES = [BASIC, REVERSED, CLOZE, CUSTOM, OCCLUSION]
DECKS = {1: "Default", 10: "Langues", 11: "Langues::Allemand"}
NOTES = [
    Note(BASIC.id, ["<b>Hund</b>", "chien"], 11, tags="vocabulaire animaux"),
    Note(REVERSED.id, ["Katze", "chat"], 11, cards=(0, 1)),
    Note(BASIC.id, ["Bonjour", "Guten Tag<br>Hallo"], 10),
    Note(CLOZE.id, ["Berlin est la capitale de {{c1::l'Allemagne}}", "Depuis 1990"], 10),
    Note(BASIC.id, ['<img src="chat.jpg">', "chat"], 10),
    Note(BASIC.id, ["Écoute [sound:hallo.mp3]", "Hallo"], 10),
    Note(CUSTOM.id, ["Un", "Deux", "Trois", "Quatre"], 10),
    Note(OCCLUSION.id, ["{{c1::image-occlusion:rect:left=.1}}", '<img src="carte.png">'], 10),
]


def read(version: str):
    return read_anki(apkg(TYPES, DECKS, NOTES, version=version), limits=LIMITS, unpacked_max=MB)


def test_one_deck_per_sub_deck_and_what_is_left_out() -> None:
    reading = read("latest")
    assert set(reading.decks) == {"Langues", "Langues::Allemand"}
    german = reading.decks["Langues::Allemand"]
    assert [card.content for card in german] == [
        Content(Kind.ONE_WAY, "**Hund**", "chien"),
        Content(Kind.BOTH_WAYS, "Katze", "chat"),
    ]
    assert german[0].labels == ("vocabulaire", "animaux")
    fronts = [card.content.front for card in reading.decks["Langues"]]
    assert fronts == [
        "Bonjour",
        "Berlin est la capitale de {{c1::l'Allemagne}}",
        "Écoute",
        "Un",
    ]
    reasons = [(note.reason, note.line) for note in reading.notes]
    assert reasons == [
        (Reason.MEDIA_LEFT_OUT, 5),
        (Reason.FRONT_EMPTY, 5),
        (Reason.MEDIA_LEFT_OUT, 6),
        (Reason.CUSTOM_NOTE_TYPE, 7),
        (Reason.IMAGE_OCCLUSION, 8),
    ]


def test_a_cloze_card_keeps_its_extra() -> None:
    """CA-02."""
    (cloze,) = [c for c in read("latest").decks["Langues"] if c.content.kind is Kind.CLOZE]
    assert cloze.content.back == "Depuis 1990"


@pytest.mark.parametrize("version", ["legacy_1", "legacy_2"])
def test_the_old_formats_give_the_same(version: str) -> None:
    """CA-28."""
    assert read(version) == read("latest")


def test_hostile_or_unknown_packages_are_refused() -> None:
    def refused(content: bytes, most: int = MB) -> str:
        with pytest.raises(AnkiRefused) as refusal:
            read_anki(content, limits=LIMITS, unpacked_max=most)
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
