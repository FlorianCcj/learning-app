"""CA-28 and CA-02: what an Anki package gives, whatever its version."""

import time

from tests.anki_files import BASIC, CLOZE, CUSTOM, OCCLUSION, REVERSED, Note, collection

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.imports.anki import read_anki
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
