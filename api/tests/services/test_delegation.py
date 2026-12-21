"""CA-06, CA-07, CA-18 and CA-37, with the database."""

from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_sharing import DECK, entries, give, shared_deck

from learning_app_api.domain.access.right import Origin, Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Mode
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.decks import edit_card, list_cards, list_decks
from learning_app_api.services.review import (
    open_review,
    rate_card,
    reset_card,
    resume_for_all,
    suspend_card,
    suspend_for_all,
)
from learning_app_api.services.sharing import list_accesses, revoke
from learning_app_api.services.trash import delete_now


@pytest.fixture
def nina(context: Context) -> UUID:
    return account(context, "nina")


def access_of(context: Context, person: UUID, deck: UUID, name: str) -> UUID:
    found = list_accesses(context, person, DECK, deck).entries
    return next(entry.id for entry in found if entry.name == name)


def offered(context: Context, person: UUID, deck: UUID) -> int:
    return len(open_review(context, person, deck, mode=Mode.CRAM, now=NOW).cards)


def test_managing_gives_at_most_the_management(
    context: Context, alice: UUID, sam: UUID, nina: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.MANAGE)
    assert list_accesses(context, sam, DECK, deck).giveable == [
        Right.READ,
        Right.EDIT,
        Right.MANAGE,
    ]
    for right in (Right.OWN, Right.CREATE):
        with pytest.raises(Forbidden):
            give(context, sam, deck, "nina", right)
    with pytest.raises(Forbidden):
        delete_now(context, sam, deck, now=NOW)
    with pytest.raises(Refused, match="share_with_creator"):
        give(context, sam, deck, "alice_d")
    give(context, sam, deck, "nina", Right.MANAGE)

    with pytest.raises(Forbidden):
        revoke(context, sam, access_of(context, sam, deck, "nina"), now=NOW)
    with pytest.raises(Forbidden):
        give(context, sam, deck, "nina", Right.READ)
    revoke(context, alice, access_of(context, alice, deck, "nina"), now=NOW)
    give(context, sam, deck, "nina", Right.EDIT)
    revoke(context, sam, access_of(context, sam, deck, "nina"), now=NOW)
    assert list_decks(context, nina) == []


def test_an_owner_adds_owners_but_never_touches_the_creator(
    context: Context, alice: UUID, sam: UUID, nina: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.OWN)
    give(context, sam, deck, "nina", Right.OWN)

    creator = list_accesses(context, sam, DECK, deck).entries[0]
    assert (creator.name, creator.id, creator.removable) == ("alice_d", None, False)
    with pytest.raises(Forbidden):
        delete_now(context, sam, deck, now=NOW)
    revoke(context, nina, access_of(context, nina, deck, "sam_k"), now=NOW)
    assert entries(context, alice, deck) == [
        ("alice_d", Right.CREATE, Origin.CREATOR),
        ("nina", Right.OWN, Origin.DIRECT),
    ]


def test_anyone_can_leave_but_nobody_removes_without_managing(
    context: Context, alice: UUID, sam: UUID, nina: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.EDIT)
    give(context, alice, deck, "nina")
    his = access_of(context, alice, deck, "sam_k")
    hers = access_of(context, alice, deck, "nina")
    with pytest.raises(Forbidden):
        revoke(context, sam, hers, now=NOW)
    with pytest.raises(NotFound):
        revoke(context, None, his, now=NOW)
    revoke(context, sam, his, now=NOW)
    assert list_decks(context, sam) == []


def test_suspending_for_all(context: Context, alice: UUID, sam: UUID, nina: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.MANAGE)
    give(context, alice, deck, "nina", Right.EDIT)
    rate_card(context, nina, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    for refused in (suspend_for_all, lambda *a, now: resume_for_all(*a)):
        with pytest.raises(Forbidden):
            refused(context, nina, card, now=NOW)
    suspend_for_all(context, sam, card, now=NOW)

    assert [offered(context, person, deck) for person in (alice, sam, nina)] == [0, 0, 0]
    (shown,) = list_cards(context, nina, deck)
    assert (shown.suspended, shown.suspended_for_all, shown.suspended_by) == (False, True, "sam_k")
    resume_for_all(context, alice, card)
    assert offered(context, nina, deck) == 1
    assert list_cards(context, nina, deck)[0].started


def test_for_oneself_nothing_changes_for_the_others(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    for person in (alice, sam):
        rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    reset_card(context, sam, card)
    suspend_card(context, sam, card, now=NOW)

    (hers,), (his,) = list_cards(context, alice, deck), list_cards(context, sam, deck)
    assert (hers.started, hers.suspended, his.started, his.suspended) == (True, False, False, True)
    assert (offered(context, alice, deck), offered(context, sam, deck)) == (1, 0)


def test_a_new_meaning_resets_everyone(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    for person in (alice, sam):
        rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    change = {"kind": Kind.ONE_WAY, "front": "ADN", "now": NOW}
    edit_card(context, alice, card, **change, back="le noyau", new_meaning=False)
    assert all(list_cards(context, person, deck)[0].started for person in (alice, sam))
    edit_card(context, alice, card, **change, back="autre", new_meaning=True)
    assert not any(list_cards(context, person, deck)[0].started for person in (alice, sam))
