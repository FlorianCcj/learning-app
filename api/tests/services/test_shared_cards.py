"""CA-19 and CA-94, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_sharing import give, shared_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Mode
from learning_app_api.services.context import AccountRequired, Context, Forbidden, NotFound
from learning_app_api.services.copies import copy_card, copy_deck
from learning_app_api.services.decks import (
    add_card,
    create_deck,
    edit_card,
    list_cards,
    list_decks,
    read_card,
    read_deck,
)
from learning_app_api.services.labels import deck_labels, label_card, label_deck, read_label
from learning_app_api.services.labels import list_labels as my_labels
from learning_app_api.services.review import open_review, overview, rate_card
from learning_app_api.services.shared_cards import choose_shared_cards, list_shared_cards
from learning_app_api.services.sharing import TargetKind, list_accesses, share

CARD = TargetKind.CARD


@pytest.fixture
def deck(context: Context, alice: UUID) -> UUID:
    return new_deck(context, alice)


@pytest.fixture
def card(context: Context, alice: UUID, sam: UUID, deck: UUID) -> UUID:
    """One card of two, shared alone with sam."""
    add_card(context, alice, deck, front="secret", back="secret", now=NOW)
    card = add_card(context, alice, deck, front="ADN", back="noyau", now=NOW).id
    share(context, alice, CARD, card, "sam_k", Right.READ, now=NOW)
    return card


def test_a_card_shared_alone_is_found_and_reviewed(context: Context, sam: UUID, card: UUID) -> None:
    found = list_shared_cards(context, sam, now=NOW)
    assert [shown.id for shown in found.cards] == [card]
    assert (found.creators, found.in_review) == ({card: "alice_d"}, False)
    assert not found.cards[0].can_edit
    assert not open_review(context, sam, None, mode=Mode.LEARN, now=NOW).cards

    choose_shared_cards(context, sam, True, now=NOW)
    for source in ({}, {"shared": True}):
        (offered,) = open_review(context, sam, None, **source, mode=Mode.LEARN, now=NOW).cards
        assert (offered.id, offered.deck_name) == (card, None)
    rated = rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    assert rated.deck_name is None
    (own,) = overview(context, sam, now=NOW).decks
    assert (own.id, own.name, own.card_count) == (None, None, 1)
    choose_shared_cards(context, sam, False, now=NOW)
    assert overview(context, sam, now=NOW).decks == []


def test_the_rest_of_its_deck_stays_out_of_reach(
    context: Context, sam: UUID, deck: UUID, card: UUID
) -> None:
    assert list_decks(context, sam) == []
    for attempt in (
        lambda: read_deck(context, sam, deck, now=NOW),
        lambda: list_cards(context, sam, deck),
        lambda: open_review(context, sam, deck, now=NOW),
        lambda: copy_deck(context, sam, deck, now=NOW),
    ):
        with pytest.raises(NotFound):
            attempt()
    assert read_card(context, sam, card).deck_name is None
    label_card(context, sam, card, ["x"], now=NOW)
    assert list_shared_cards(context, sam, now=NOW).labels == {card: ["x"]}
    (carried,) = read_label(context, sam, my_labels(context, sam)[0].id, now=NOW).cards
    assert (carried.front, carried.deck_name) == ("ADN", None)


def test_the_one_who_manages_a_card_alone_does_not_see_who_has_the_deck(
    context: Context, alice: UUID, sam: UUID, deck: UUID, card: UUID
) -> None:
    account(context, "nina")
    give(context, alice, deck, "nina")
    share(context, alice, CARD, card, "sam_k", Right.MANAGE, now=NOW)
    names = {entry.name for entry in list_accesses(context, sam, CARD, card).entries}
    assert names == {"alice_d", "sam_k"}
    names = {entry.name for entry in list_accesses(context, alice, CARD, card).entries}
    assert names == {"alice_d", "sam_k", "nina"}


def test_a_card_already_in_a_shared_deck_is_not_listed_again(
    context: Context, alice: UUID, sam: UUID, deck: UUID, card: UUID
) -> None:
    give(context, alice, deck, "sam_k")
    assert list_shared_cards(context, sam, now=NOW).cards == []
    assert list_shared_cards(context, alice, now=NOW).cards == []
    assert list_shared_cards(context, None, now=NOW).cards == []


def test_an_invitation_to_a_card_opens_with_the_list(
    context: Context, alice: UUID, card: UUID
) -> None:
    share(context, alice, CARD, card, "nina@example.com", Right.EDIT, now=NOW)
    nina = account(context, "nina")
    assert len(list_shared_cards(context, nina, now=NOW).cards) == 1
    held = [entry.name for entry in list_accesses(context, alice, CARD, card).entries]
    assert held == ["alice_d", "sam_k", "nina"]


def test_a_copy_is_mine_and_independent(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    add_card(context, alice, deck, kind=Kind.BOTH_WAYS, front="b", back="c", now=NOW)
    label_deck(context, alice, deck, ["private"], now=NOW)
    label_card(context, alice, card, ["private"], now=NOW)
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    copy = copy_deck(context, sam, deck, now=NOW + timedelta(hours=1))

    mine = read_deck(context, sam, copy, now=NOW)
    assert (mine.right, mine.creator, mine.card_count) == (Right.CREATE, None, 2)
    assert (mine.copied_from, mine.in_review, mine.shared) == ("Biologie", True, False)
    assert not any(shown.started for shown in list_cards(context, sam, copy))
    assert deck_labels(context, sam, copy) == ([], {}, [])
    with pytest.raises(NotFound):
        read_deck(context, alice, copy, now=NOW)

    change = {"kind": Kind.ONE_WAY, "front": "changed", "back": "x", "new_meaning": True}
    edit_card(context, alice, card, **change, now=NOW)
    assert [c.content.front for c in list_cards(context, sam, copy)] == ["ADN", "b"]


def test_i_copy_a_card_into_one_of_my_decks(context: Context, sam: UUID, card: UUID) -> None:
    own = new_deck(context, sam, "À moi")
    assert copy_card(context, sam, card, deck_id=own, deck_name=None, now=NOW) == own
    (copied,) = list_cards(context, sam, own)
    # The name of a deck that I cannot read does not come with the copy.
    assert (copied.content.front, copied.copied_from, copied.can_delete) == ("ADN", "", True)
    new = copy_card(context, sam, copied.id, deck_id=None, deck_name="Neuf", now=NOW)
    assert list_cards(context, sam, new)[0].copied_from == "À moi"


def test_copying_needs_an_account_and_the_right_to_edit_the_target(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    with pytest.raises(Forbidden):
        copy_card(context, sam, card, deck_id=deck, deck_name=None, now=NOW)
    own = create_deck(context, None, "Sans compte", now=NOW).deck.id
    for attempt in (
        lambda: copy_deck(context, None, own, now=NOW),
        lambda: copy_card(context, None, card, deck_id=None, deck_name="x", now=NOW),
        lambda: choose_shared_cards(context, None, True, now=NOW),
    ):
        with pytest.raises(AccountRequired):
            attempt()
