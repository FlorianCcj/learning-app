import pytest

from learning_app_api.domain.imports.reading import (
    ImportedCard,
    Limits,
    Reason,
    deck_name_from,
    without_duplicates,
)


def test_identical_cards_are_left_out_and_close_ones_pointed_out() -> None:
    cards = [
        ImportedCard(1, "a", "b"),  # already there
        ImportedCard(2, "a", "autre"),  # same front
        ImportedCard(3, "c", "d"),
        ImportedCard(4, "c", "d"),  # twice in the file
    ]
    fresh, notes = without_duplicates(cards, [("a", "b")])

    assert [card.line for card in fresh] == [2, 3]
    assert [(note.reason, note.line) for note in notes] == [
        (Reason.DUPLICATE, 1),
        (Reason.SAME_FRONT, 2),
        (Reason.DUPLICATE, 4),
    ]


@pytest.mark.parametrize(
    ("file_name", "name"),
    [
        ("animaux.csv", "animaux"),
        ("a.b.md", "a.b"),
        ("x" * 20 + ".csv", "x" * 10),
        (" .csv", None),
    ],
)
def test_the_file_names_the_deck(file_name, name) -> None:
    assert deck_name_from(file_name, Limits(name_chars=10, card_chars=10)) == name
