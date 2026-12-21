from uuid import uuid7

import pytest

from learning_app_api.domain.access.right import (
    Origin,
    Path,
    Right,
    best,
    can_give,
    can_take_back,
    through_deck,
    through_folder,
)

READ, EDIT, MANAGE, OWN, CREATE = Right
HERE = uuid7()


def test_the_highest_right_wins() -> None:
    read, edit = Path(READ, Origin.DIRECT), Path(EDIT, Origin.FOLDER, HERE)
    assert best([read, None, edit]) == edit
    assert best([None]) is None


@pytest.mark.parametrize(
    ("on_folder", "on_content"),
    [(READ, READ), (EDIT, EDIT), (MANAGE, EDIT), (OWN, EDIT), (CREATE, EDIT)],
)
def test_a_folder_gives_at_most_the_edition(on_folder: Right, on_content: Right) -> None:
    path = through_folder(Path(on_folder, Origin.DIRECT), HERE)
    assert path == Path(on_content, Origin.FOLDER, HERE)


def test_who_owns_the_deck_does_not_own_its_cards() -> None:
    assert through_deck(Path(CREATE, Origin.CREATOR), HERE) == Path(MANAGE, Origin.DECK, HERE)
    folder = Path(EDIT, Origin.FOLDER, uuid7())
    assert through_deck(folder, HERE) == folder


def test_nobody_gives_more_than_their_own_right() -> None:
    given = {mine: [right for right in Right if can_give(mine, right)] for mine in Right}
    assert given == {
        READ: [],
        EDIT: [],
        MANAGE: [READ, EDIT, MANAGE],
        OWN: [READ, EDIT, MANAGE, OWN],
        CREATE: [READ, EDIT, MANAGE, OWN],
    }


def test_a_right_is_only_taken_back_from_below_or_between_owners() -> None:
    taken = {
        mine: [held for held in (READ, EDIT, MANAGE, OWN) if can_take_back(mine, held)]
        for mine in Right
    }
    assert taken == {
        READ: [],
        EDIT: [],
        MANAGE: [READ, EDIT],
        OWN: [READ, EDIT, MANAGE, OWN],
        CREATE: [READ, EDIT, MANAGE, OWN],
    }
