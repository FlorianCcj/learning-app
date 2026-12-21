import time

from learning_app_api.domain.imports.markdown import read_markdown
from learning_app_api.domain.imports.reading import Limits, Reason

NOTES = """# Génétique

Cours du 3 mars.

## Qu'est-ce qu'un gène ?

Un segment d'ADN.

### Exemple
- la couleur des yeux

## Où est l'ADN ? ##
```sh
## pas un titre
```
"""


def read(text: str, *, name_chars: int = 100, card_chars: int = 500):
    return read_markdown(text, limits=Limits(name_chars, card_chars))


def test_titles_become_cards() -> None:
    reading = read(NOTES)

    assert reading.deck_name == "Génétique"
    assert [(card.line, card.front, card.back) for card in reading.cards] == [
        (
            5,
            "Qu'est-ce qu'un gène ?",
            "Un segment d'ADN.\n\n### Exemple\n- la couleur des yeux",
        ),
        (12, "Où est l'ADN ?", "```sh\n## pas un titre\n```"),
    ]
    assert [(note.reason, note.line, note.text) for note in reading.notes] == [
        (Reason.TEXT_OUTSIDE_CARDS, 3, "Cours du 3 mars.")
    ]


def test_a_title_without_text_is_refused() -> None:
    reading = read("## Seul\n## Autre\ntexte\n")

    assert [card.front for card in reading.cards] == ["Autre"]
    assert [(note.reason, note.line) for note in reading.notes] == [(Reason.BACK_EMPTY, 1)]


def test_a_second_chapter_is_not_lost_in_silence() -> None:
    reading = read("# Un\n## a\nb\n# Deux\nintro\n## c\nd\n")

    assert reading.deck_name == "Un"
    assert [(card.front, card.back) for card in reading.cards] == [("a", "b"), ("c", "d")]
    assert [note.text for note in reading.notes] == ["# Deux", "intro"]


def test_a_title_too_long_does_not_name_the_deck() -> None:
    assert read("# " + "x" * 11 + "\n## a\nb", name_chars=10).deck_name is None


def test_windows_lines_and_no_title() -> None:
    reading = read("## a\r\nb\r\n")

    assert (reading.deck_name, [(card.front, card.back) for card in reading.cards]) == (
        None,
        [("a", "b")],
    )


def test_a_long_title_line_takes_little_time() -> None:
    """#26: the time grows with the length, not with its square."""
    start = time.perf_counter()
    read("# a" + " " * 40_000 + "b\n")
    assert time.perf_counter() - start < 1.0


def test_closing_hashes_leave_the_title() -> None:
    assert [c.front for c in read("## Où ? ##\nx\n## #\ny\n## a#\nz\n").cards] == [
        "Où ?",
        "#",
        "a#",
    ]
