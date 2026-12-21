"""CA-53 and CA-02: what a deck becomes in an Anki collection. The package itself is tested in
`tests/store/test_anki_package.py`."""

from itertools import count

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.exports.anki import ExportedCard, build_anki, to_html

CARDS = [
    ExportedCard(Content(Kind.ONE_WAY, "**Hund**", "chien"), ("animaux", "mot allemand")),
    ExportedCard(Content(Kind.BOTH_WAYS, "Katze", "chat")),
    ExportedCard(Content(Kind.CLOZE, "{{c1::Berlin}} et {{c2::Bonn}}", "Depuis *1990*")),
]


def test_one_note_per_card_and_one_anki_card_per_part() -> None:
    numbers = count(1)
    export = build_anki(
        "Allemand", CARDS, now_seconds=1_800_000_000, guid=lambda: f"g{next(numbers)}"
    )
    assert [note[1] for note in export.notes] == ["g1", "g2", "g3"]
    assert [note[4] for note in export.notes] == [" animaux mot_allemand ", "", ""]
    assert [(card[1], card[3]) for card in export.cards] == [
        (export.notes[0][0], 0),
        (export.notes[1][0], 0),
        (export.notes[1][0], 1),
        (export.notes[2][0], 0),
        (export.notes[2][0], 1),
    ]


def test_markdown_becomes_simple_html() -> None:
    assert to_html("**a** *b* `<c>`\nd") == "<b>a</b> <i>b</i> <code>&lt;c&gt;</code><br>d"
