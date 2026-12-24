"""CA-53 and CA-02: what a deck becomes in an Anki collection. The package itself is tested in
`tests/store/test_anki_package.py`."""

import time
from itertools import count

import pytest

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


@pytest.mark.parametrize(
    ("markdown", "html"),
    [
        ("*a* et *b*", "<i>a</i> et <i>b</i>"),
        ("2 * 3 * 4", "2 * 3 * 4"),
        ("*a *b*", "<i>a *b</i>"),
        ("a*b*c", "a*b*c"),
        ("*a\nb*", "<i>a<br>b</i>"),
        ("*a", "*a"),
        ("**", "**"),
    ],
)
def test_italic_marks(markdown: str, html: str) -> None:
    assert to_html(markdown) == html


@pytest.mark.parametrize("mark", [" *a", "*a ", "**a", "==a", "`a", "* ", "**", "*"])
def test_a_card_full_of_marks_takes_little_time(mark: str) -> None:
    """#51: the time grows with the length of the card, not its square."""
    start = time.perf_counter()
    to_html(mark * 50_000)
    assert time.perf_counter() - start < 1
