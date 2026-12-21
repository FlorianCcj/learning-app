"""CA-21, CA-22 and CA-60, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_accounts import rows
from tests.services.test_decks import new_deck
from tests.services.test_delegation import access_of
from tests.services.test_notifications import kinds, told
from tests.services.test_selection import cards_in
from tests.services.test_sharing import give, shared_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.card_errors import report_error
from learning_app_api.services.context import Context, Forbidden, NotFound
from learning_app_api.services.copies import copy_deck
from learning_app_api.services.decks import (
    add_card,
    delete_card,
    edit_card,
    list_cards,
    list_decks,
    read_deck,
)
from learning_app_api.services.review import overview, rate_card, suspend_for_all
from learning_app_api.services.sharing import TargetKind, revoke, share
from learning_app_api.services.trash import (
    Consequences,
    cancel,
    consequences,
    delete_later,
    delete_now,
    erase_deleted_decks,
    list_trash,
)

LATER = NOW + timedelta(days=30)
EDIT = {"kind": Kind.ONE_WAY, "front": "new", "back": "x", "new_meaning": False}


@pytest.fixture(autouse=True)
def today(set_clock) -> None:
    set_clock(NOW)


def test_later_the_others_are_told_still_read_it_and_can_copy_it(
    context: Context, alice: UUID, sam: UUID, set_clock
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.MANAGE)
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    delete_later(context, alice, deck, now=NOW)

    shown = told(context, sam)[0]
    assert (shown.kind, shown.params) == (
        NotificationKind.DECK_DELETED_LATER,
        {"name": "Biologie", "days": 30},
    )
    (found,) = list_decks(context, sam)
    assert (found.erased_in_days, found.right) == (30, Right.READ)
    set_clock(NOW + timedelta(days=28, hours=1))
    assert read_deck(context, sam, deck, now=NOW).erased_in_days == 2
    assert list_cards(context, sam, deck)[0].started
    copy = copy_deck(context, sam, deck, now=NOW)

    assert erase_deleted_decks(context, LATER - timedelta(seconds=1)) == 0
    assert erase_deleted_decks(context, LATER) == 1
    (left,) = list_decks(context, sam)
    assert (left.id, left.erased_in_days) == (copy, None)
    assert rows(context, "cards") == 1


def test_until_then_nobody_changes_it_not_even_its_creator(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.OWN)
    his = add_card(context, sam, deck, front="Q", back="R", now=NOW).id
    delete_later(context, alice, deck, now=NOW)
    for person in (alice, sam):
        for refused in (
            lambda who: add_card(context, who, deck, front="Q", back="R", now=NOW),
            lambda who: edit_card(context, who, his, **EDIT, now=NOW),
            lambda who: delete_card(context, who, his, now=NOW),
            lambda who: suspend_for_all(context, who, card, now=NOW),
            lambda who: give(context, who, deck, "sam_k"),
            lambda who: report_error(context, who, card, "faux", now=NOW),
        ):
            with pytest.raises(Forbidden):
                refused(person)
        cards = list_cards(context, person, deck)
        assert not any(one.can_edit or one.can_delete or one.can_manage for one in cards)


def test_past_the_date_it_is_gone_even_before_the_daily_run(
    context: Context, alice: UUID, sam: UUID, set_clock
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    share(context, alice, TargetKind.CARD, card, "sam_k", Right.READ, now=NOW)
    delete_later(context, alice, deck, now=NOW)
    set_clock(LATER)
    for person in (alice, sam):
        assert list_decks(context, person) == []
        assert overview(context, person, now=LATER).decks == []
        with pytest.raises(NotFound):
            list_cards(context, person, deck)
        with pytest.raises(NotFound):
            rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=LATER)
    assert list_trash(context, alice) == []
    with pytest.raises(NotFound):
        cancel(context, alice, deck, now=LATER)


def test_cancelled_everyone_finds_their_rights_and_progress(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    for person in (alice, sam):
        rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    delete_later(context, alice, deck, now=NOW)
    assert [(one.id, one.erased_in_days) for one in list_trash(context, alice)] == [(deck, 30)]
    assert list_trash(context, sam) == list_trash(context, None) == []
    with pytest.raises(Forbidden):
        cancel(context, sam, deck, now=NOW)

    for _ in range(2):
        cancel(context, alice, deck, now=NOW)
    assert list_trash(context, alice) == []
    (found,) = list_decks(context, sam)
    assert (found.right, found.erased_in_days) == (Right.EDIT, None)
    assert all(list_cards(context, person, deck)[0].started for person in (alice, sam))
    assert kinds(context, sam)[:2] == [
        NotificationKind.DECK_KEPT,
        NotificationKind.DECK_DELETED_LATER,
    ]


def test_now_each_one_keeps_the_cards_they_worked_on(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, changed = shared_deck(context, alice, "sam_k", Right.EDIT)
    nina = account(context, "nina")
    give(context, alice, deck, "nina")
    cards_in(context, alice, deck, 2)
    edit_card(context, sam, changed, **EDIT, now=NOW)
    for n in range(5):
        add_card(context, sam, deck, front=f"his {n}", back="R", now=NOW)
    assert consequences(context, alice, deck) == Consequences(8, 2, {"sam_k": 5}, 30)
    delete_now(context, alice, deck, now=NOW)

    for person in (alice, sam, nina):
        assert list_decks(context, person) == []
        with pytest.raises(NotFound):
            list_cards(context, person, deck)
    assert list_trash(context, nina) == list_trash(context, alice) == []
    (kept,) = list_trash(context, sam)
    assert (kept.name, kept.card_count, kept.kept, kept.erased_in_days) == ("Biologie", 6, True, 30)
    fronts = [card.content.front for card in list_cards(context, sam, kept.id)]
    assert fronts == ["new", *(f"his {n}" for n in range(5))]
    assert kinds(context, nina)[0] is NotificationKind.DECK_DELETED
    his = told(context, sam)[0]
    assert (his.kind, his.params["count"], his.target[1]) == (
        NotificationKind.DECK_DELETED_CARDS_KEPT,
        6,
        kept.id,
    )
    # It comes back by copying it, not by cancelling what someone else decided.
    with pytest.raises(Forbidden):
        cancel(context, sam, kept.id, now=NOW)
    copy = copy_deck(context, sam, kept.id, now=NOW)
    assert [found.id for found in list_decks(context, sam)] == [copy]
    assert overview(context, sam, now=NOW).decks[0].card_count == 6
    with pytest.raises(NotFound):
        list_cards(context, nina, kept.id)


def test_a_lost_access_does_not_bring_back_what_others_wrote(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, changed = shared_deck(context, alice, "sam_k", Right.EDIT)
    edit_card(context, sam, changed, **EDIT, now=NOW)
    add_card(context, sam, deck, front="his", back="R", now=NOW)
    revoke(context, alice, access_of(context, alice, deck, "sam_k"), now=NOW)
    edit_card(context, alice, changed, **EDIT | {"front": "secret"}, now=NOW)
    delete_now(context, alice, deck, now=NOW)
    (kept,) = list_trash(context, sam)
    assert [card.content.front for card in list_cards(context, sam, kept.id)] == ["his"]


def test_who_cannot_delete(context: Context, alice: UUID, sam: UUID) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.OWN)
    for action in (consequences, delete_now, delete_later):
        when = {} if action is consequences else {"now": NOW}
        with pytest.raises(Forbidden):
            action(context, sam, deck, **when)
        with pytest.raises(NotFound):
            action(context, account(context, f"n{action.__name__}"[:20]), deck, **when)


def test_after_all_now(context: Context, alice: UUID, sam: UUID) -> None:
    deck, _ = shared_deck(context, alice, "sam_k")
    delete_later(context, alice, deck, now=NOW)
    delete_now(context, alice, deck, now=NOW)
    assert list_decks(context, sam) == list_trash(context, alice) == []
    new_deck(context, alice)
    assert len(list_decks(context, alice)) == 1
