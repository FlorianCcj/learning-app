"""CA-01 and CA-29: my decks and cards are mine, and they stay."""

from datetime import UTC, datetime
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text

from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.decks import add_card, create_deck, list_cards, list_decks, read_deck
from learning_app_api.services.sessions import identify

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


@pytest.fixture
def lea(context: Context) -> UUID:
    return person(context)


@pytest.fixture
def hugo(context: Context) -> UUID:
    return person(context)


def person(context: Context) -> UUID:
    token = create_deck(context, None, "Premier deck", now=NOW).new_session
    found = identify(context, token, now=NOW)
    assert found
    return found


def new_deck(context: Context, creator: UUID, name: str = "Biologie") -> UUID:
    return create_deck(context, creator, name, now=NOW).deck.id


def rows(context: Context, table: str) -> int:
    with context.database.read() as session:
        return session.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()  # noqa: S608


def test_i_find_my_decks_the_newest_first(context: Context, lea: UUID) -> None:
    new_deck(context, lea, "Biologie")
    new_deck(context, lea, "Génétique")

    assert [deck.name for deck in list_decks(context, lea)] == [
        "Génétique",
        "Biologie",
        "Premier deck",
    ]


def test_i_find_my_cards_in_the_order_i_wrote_them(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    add_card(context, lea, deck, front="ADN ?", back="Dans le noyau", now=NOW)
    add_card(context, lea, deck, front="ATP ?", back="La mitochondrie", now=NOW)

    assert [(card.front, card.back) for card in list_cards(context, lea, deck)] == [
        ("ADN ?", "Dans le noyau"),
        ("ATP ?", "La mitochondrie"),
    ]


def test_each_deck_says_how_many_cards_it_has(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    new_deck(context, lea, "Vide")
    for number in range(3):
        add_card(context, lea, deck, front=f"Q{number}", back="R", now=NOW)

    counts = {found.name: found.card_count for found in list_decks(context, lea)}
    assert counts == {"Biologie": 3, "Vide": 0, "Premier deck": 0}
    assert read_deck(context, lea, deck).card_count == 3


def test_a_second_deck_does_not_open_a_second_session(context: Context, lea: UUID) -> None:
    assert create_deck(context, lea, "Génétique", now=NOW).new_session is None


def test_another_person_does_not_see_my_decks(context: Context, lea: UUID, hugo: UUID) -> None:
    new_deck(context, lea, "Secret")

    assert "Secret" not in [deck.name for deck in list_decks(context, hugo)]
    assert list_decks(context, None) == []


ACTIONS = {
    "read": lambda context, who, deck: read_deck(context, who, deck),
    "list cards": lambda context, who, deck: list_cards(context, who, deck),
    "add a card": lambda context, who, deck: add_card(
        context, who, deck, front="Q", back="R", now=NOW
    ),
}


@pytest.mark.parametrize("action", ACTIONS.values(), ids=ACTIONS.keys())
def test_another_person_is_refused_as_if_the_deck_did_not_exist(
    context: Context, lea: UUID, hugo: UUID, action
) -> None:
    deck = new_deck(context, lea)
    refusals = []
    for who, target in [(hugo, deck), (None, deck), (hugo, uuid7())]:
        with pytest.raises(NotFound) as refusal:
            action(context, who, target)
        refusals.append(refusal.value.code)

    assert refusals == ["deck_not_found"] * 3
    assert list_cards(context, lea, deck) == []


@pytest.mark.parametrize(
    ("name", "code", "limit"), [("  ", "name_empty", None), ("x" * 101, "name_too_long", 100)]
)
def test_a_refused_name_leaves_nothing_behind(context: Context, name, code, limit) -> None:
    with pytest.raises(Refused) as refusal:
        create_deck(context, None, name, now=NOW)

    assert (refusal.value.code, refusal.value.limit) == (code, limit)
    assert rows(context, "decks") == rows(context, "users") == rows(context, "sessions") == 0


@pytest.mark.parametrize(
    ("front", "back", "code", "limit"),
    [
        ("", "R", "front_empty", None),
        ("Q", " ", "back_empty", None),
        ("x" * 10_001, "R", "front_too_long", 10_000),
        ("Q", "x" * 10_001, "back_too_long", 10_000),
    ],
)
def test_a_refused_card_is_not_added(context: Context, lea: UUID, front, back, code, limit) -> None:
    deck = new_deck(context, lea)
    with pytest.raises(Refused) as refusal:
        add_card(context, lea, deck, front=front, back=back, now=NOW)

    assert (refusal.value.code, refusal.value.limit) == (code, limit)
    assert list_cards(context, lea, deck) == []


def test_everything_is_still_there_after_a_restart(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    add_card(context, lea, deck, front="ADN ?", back="Dans le noyau", now=NOW)
    context.database.engine.dispose()

    restarted = Context.open(context.settings)
    assert read_deck(restarted, lea, deck).name == "Biologie"
    assert [card.front for card in list_cards(restarted, lea, deck)] == ["ADN ?"]
