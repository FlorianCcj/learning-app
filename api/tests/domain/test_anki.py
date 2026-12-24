"""CA-28 and CA-02: what an Anki package gives, whatever its version."""

import time
from dataclasses import replace

import pytest
from tests.anki_files import BASIC, CLOZE, CUSTOM, OCCLUSION, REVERSED, Note, collection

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


def read():
    return read_anki(collection(TYPES, DECKS, NOTES), limits=LIMITS)


def test_one_deck_per_sub_deck_and_what_is_left_out() -> None:
    reading = read()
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
    (cloze,) = [c for c in read().decks["Langues"] if c.content.kind is Kind.CLOZE]
    assert cloze.content.back == "Depuis 1990"


def test_a_field_full_of_unclosed_tags_takes_little_time() -> None:
    """#26: the time grows with the length, not with its square."""
    notes = [Note(BASIC.id, ["<img" * 100_000 + "[sound:" * 100_000, "b"], 10)]
    start = time.perf_counter()
    read_anki(collection(TYPES, DECKS, notes), limits=LIMITS)
    assert time.perf_counter() - start < 1.0


def test_a_note_keeps_its_first_labels() -> None:
    """#50."""
    notes = [Note(BASIC.id, ["Hund", "chien"], 11, tags="un deux trois")]
    reading = read_anki(collection(TYPES, DECKS, notes), limits=replace(LIMITS, labels=2))
    assert reading.decks["Langues::Allemand"][0].labels == ("un", "deux")
    assert [(note.reason, note.text) for note in reading.notes] == [(Reason.LABEL_LIMIT, "trois")]


def test_a_field_far_too_long_is_refused_without_being_converted() -> None:
    """#47: its markup alone would take long to read."""
    notes = [
        Note(BASIC.id, ["<b></b>" * 1_000_000, "chien"], 11),
        Note(BASIC.id, ["Katze", "<b></b>" * 1_000_000], 11),
        Note(BASIC.id, ['Hund <img src="' + "a" * 1_000_000 + '">', "chien"], 11),
    ]
    start = time.perf_counter()
    reading = read_anki(collection(TYPES, DECKS, notes), limits=LIMITS)
    assert time.perf_counter() - start < 1
    assert [(note.reason, note.line) for note in reading.notes] == [
        (Reason.FRONT_TOO_LONG, 1),
        (Reason.BACK_TOO_LONG, 2),
        (Reason.MEDIA_LEFT_OUT, 3),
    ]


def test_reading_the_notes_stops_when_time_is_up() -> None:
    """#47: turning them into cards counts in the time given."""
    with pytest.raises(AnkiRefused, match="anki_too_slow"):
        read_anki(collection(TYPES, DECKS, NOTES), limits=LIMITS, out_of_time=lambda: True)
