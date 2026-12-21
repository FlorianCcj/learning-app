"""CA-15, CA-69, CA-70 and CA-74, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW
from tests.services.test_accounts import rows
from tests.services.test_decks import new_deck
from tests.services.test_sharing import give, shared_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.context import Conflict, Context, Forbidden, NotFound
from learning_app_api.services.decks import add_card, edit_card, list_cards, read_card
from learning_app_api.services.labels import deck_labels, label_card, list_labels
from learning_app_api.services.review import rate_card
from learning_app_api.services.selection import (
    Correction,
    correct,
    count_reviewers,
    delete,
    erase_deleted_cards,
    label,
    move,
    restore,
    suspend,
)


def cards_in(context: Context, person: UUID, deck: UUID, count: int) -> list[UUID]:
    return [
        add_card(context, person, deck, front=f"Q{n}", back=f"R{n}", now=NOW).id
        for n in range(count)
    ]


def fronts(context: Context, person: UUID, deck: UUID) -> list[str]:
    return [card.content.front for card in list_cards(context, person, deck)]


def rate(context: Context, person: UUID, card: UUID) -> None:
    rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)


def test_deleted_cards_come_back_in_time(context: Context, alice: UUID) -> None:
    deck = new_deck(context, alice)
    cards = cards_in(context, alice, deck, 4)
    rate(context, alice, cards[0])
    label_card(context, alice, cards[0], ["x"], now=NOW)
    assert delete(context, alice, cards[:3], now=NOW).done == cards[:3]
    assert fronts(context, alice, deck) == ["Q3"]
    assert list_labels(context, alice)[0].item_count == 0
    with pytest.raises(NotFound):
        rate(context, alice, cards[0])

    soon = NOW + timedelta(seconds=10)
    assert restore(context, alice, cards[:2], now=soon).done == cards[:2]
    assert fronts(context, alice, deck) == ["Q0", "Q1", "Q3"]
    assert list_cards(context, alice, deck)[0].started
    late = restore(context, alice, cards[2:3], now=NOW + timedelta(seconds=21))
    assert late.refused == {cards[2]: ("card_not_found", None)}
    assert erase_deleted_cards(context, NOW + timedelta(minutes=1)) == 1
    assert rows(context, "cards") == 3


def test_only_whoever_deleted_a_card_brings_it_back(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.OWN)
    delete(context, alice, [card], now=NOW)
    for person in (sam, None):
        assert restore(context, person, [card], now=NOW).done == []


def test_a_card_of_someone_else_is_kept_with_the_reason(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, hers = shared_deck(context, alice, "sam_k", Right.OWN)
    (his,) = cards_in(context, sam, deck, 1)
    outcome = delete(context, sam, [hers, his, uuid7()], now=NOW)

    assert outcome.done == [his]
    assert [code for code, _ in outcome.refused.values()] == [
        "card_of_someone_else",
        "card_not_found",
    ]
    assert fronts(context, alice, deck) == ["ADN"]


def test_several_corrections_at_once(context: Context, alice: UUID, sam: UUID) -> None:
    deck, _ = shared_deck(context, alice, "sam_k")
    cards = cards_in(context, alice, deck, 5)
    for card in cards:
        rate(context, sam, card)
    rate(context, alice, cards[0])
    assert count_reviewers(context, alice, cards) == 2
    assert count_reviewers(context, alice, cards[1:]) == 1
    corrections = [
        Correction(card, Kind.ONE_WAY, f"corrected {n}", f"R{n}", new_meaning=n > 0, version=1)
        for n, card in enumerate(cards[:4])
    ]
    corrections.append(Correction(cards[4], Kind.ONE_WAY, "", "R", new_meaning=True, version=1))
    outcome = correct(context, alice, corrections, now=NOW)

    assert (outcome.done, outcome.refused) == (cards[:4], {cards[4]: ("front_empty", None)})
    started = [card.started for card in list_cards(context, sam, deck)[1:]]
    assert started == [True, False, False, False, True]


def test_two_people_do_not_overwrite_each_other(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    seen = read_card(context, sam, card).version
    change = {"kind": Kind.ONE_WAY, "back": "noyau", "new_meaning": False, "now": NOW}
    edit_card(context, alice, card, **change, front="L'ADN", version=seen)
    with pytest.raises(Conflict, match="card_changed"):
        edit_card(context, sam, card, **change, front="ADN ?", version=seen)

    assert fronts(context, alice, deck) == ["L'ADN"]
    edit_card(
        context, sam, card, **change, front="ADN ?", version=read_card(context, sam, card).version
    )


def test_moving_keeps_the_progress_of_those_who_reach_both_decks(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    other = new_deck(context, alice, "Génétique")
    give(context, alice, other, "sam_k")
    for person in (alice, sam):
        rate(context, person, card)
    assert move(context, alice, [card], other).done == [card]

    assert fronts(context, sam, deck) == []
    assert all(list_cards(context, person, other)[0].started for person in (alice, sam))


def test_moving_needs_to_manage_both_decks(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    (his,) = cards_in(context, sam, deck, 1)
    own = new_deck(context, sam, "À moi")
    assert move(context, sam, [card, his], own).refused.keys() == {card, his}
    with pytest.raises(Forbidden):
        move(context, sam, cards_in(context, sam, own, 1), deck)
    with pytest.raises(NotFound):
        move(context, sam, [his], new_deck(context, alice))


def test_labels_and_suspensions_are_ones_own(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    label_card(context, sam, card, ["déjà"], now=NOW)
    for _ in range(2):
        label(context, sam, [card], ["partiel", "Partiel"], now=NOW)
    suspend(context, sam, [card], now=NOW)

    assert sorted(deck_labels(context, sam, deck)[1][card]) == ["Partiel", "déjà"]
    assert deck_labels(context, alice, deck)[1] == {}
    assert [list_cards(context, who, deck)[0].suspended for who in (alice, sam)] == [False, True]


def test_nothing_is_done_on_the_cards_of_someone_else(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice)
    cards = cards_in(context, alice, deck, 1)
    own = new_deck(context, sam)
    wrong = [Correction(cards[0], Kind.ONE_WAY, "a", "b", new_meaning=True, version=None)]
    for who in (sam, None):
        for outcome in (
            delete(context, who, cards, now=NOW),
            suspend(context, who, cards, now=NOW),
            label(context, who, cards, ["x"], now=NOW),
            correct(context, who, wrong, now=NOW),
        ):
            assert outcome.refused == {cards[0]: ("card_not_found", None)}
        with pytest.raises(NotFound):
            count_reviewers(context, who, cards)
    assert move(context, sam, cards, own).refused == {cards[0]: ("card_not_found", None)}
