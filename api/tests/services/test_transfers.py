"""CA-38: handing over the role of creator, with the database."""

from datetime import timedelta
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import decks_in, tag
from tests.services.test_notifications import kinds
from tests.services.test_selection import cards_in
from tests.services.test_sharing import give

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import readable_card
from learning_app_api.services.catalog import publish
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.decks import read_deck
from learning_app_api.services.labels import label_card, label_deck
from learning_app_api.services.sharing import TargetKind, list_accesses, share
from learning_app_api.services.transfers import (
    advance_transfers,
    answer,
    cancel,
    my_offers,
    offer,
    read_transfer,
)
from learning_app_api.services.trash import delete_later, delete_now

DECK = TargetKind.DECK
LATER = NOW + timedelta(days=31)


def test_the_creator_keeps_the_role_until_someone_accepts(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice, "Analyse")
    offer(context, alice, DECK, deck, "sam_k", now=NOW)
    assert read_transfer(context, alice, DECK, deck).candidate == "sam_k"
    (offered,) = my_offers(context, sam, now=NOW)
    assert (offered.name, offered.creator) == ("Analyse", "alice_d")
    assert NotificationKind.TRANSFER_OFFERED in kinds(context, sam)
    assert read_deck(context, alice, deck, now=NOW).creator is None
    answer(context, sam, offered.id, accept=True, now=NOW)
    assert read_deck(context, sam, deck, now=NOW).creator is None
    assert read_deck(context, alice, deck, now=NOW).right == Right.OWN
    with pytest.raises(Forbidden):
        offer(context, alice, DECK, deck, "sam_k", now=NOW)
    with pytest.raises(Forbidden):
        delete_now(context, alice, deck, now=NOW)
    assert NotificationKind.TRANSFER_ACCEPTED in kinds(context, alice)


def test_cancel_before_anyone_accepts(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    offer(context, alice, DECK, deck, "sam_k", now=NOW)
    (offered,) = my_offers(context, sam, now=NOW)
    cancel(context, alice, DECK, deck, now=NOW)
    with pytest.raises(NotFound):
        answer(context, sam, offered.id, accept=True, now=NOW)
    assert read_transfer(context, alice, DECK, deck) is None


def test_only_the_creator_offers_the_role_and_nobody_takes_it(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-38: an owner cannot remove the creator, nor hand over the role."""
    deck = new_deck(context, alice, "Analyse")
    give(context, alice, deck, "sam_k", Right.OWN)
    with pytest.raises(Forbidden):
        offer(context, sam, DECK, deck, "sam_k", now=NOW)
    creator = [
        a for a in list_accesses(context, sam, DECK, deck).entries if a.right is Right.CREATE
    ]
    assert [a.id for a in creator] == [None]
    with pytest.raises(Refused):
        offer(context, alice, DECK, deck, "alice_d", now=NOW)
    with pytest.raises(NotFound):
        offer(context, alice, DECK, deck, "personne", now=NOW)
    nina = account(context, "nina")
    offer(context, alice, DECK, deck, "nina", now=NOW)
    (offered,) = my_offers(context, nina, now=NOW)
    with pytest.raises(NotFound):
        answer(context, sam, offered.id, accept=True, now=NOW)


def test_a_refusal_suggests_the_next_one_then_offers_it_on_its_own(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-38: the oldest owner comes first; without an answer from the creator, they are asked."""
    deck = new_deck(context, alice, "Analyse")
    nina, omar = account(context, "nina"), account(context, "omar")
    give(context, alice, deck, "omar", Right.READ)
    give(context, alice, deck, "nina", Right.OWN)
    offer(context, alice, DECK, deck, "sam_k", now=NOW)
    (offered,) = my_offers(context, sam, now=NOW)
    answer(context, sam, offered.id, accept=False, now=NOW)
    state = read_transfer(context, alice, DECK, deck)
    assert (state.candidate, state.suggested) == (None, "nina")
    assert state.offered_at == NOW + timedelta(days=7)
    assert NotificationKind.TRANSFER_DECLINED in kinds(context, alice)
    assert advance_transfers(context, NOW + timedelta(days=6)) == 0
    assert advance_transfers(context, NOW + timedelta(days=7)) == 1
    later = NOW + timedelta(days=7)
    assert [o.name for o in my_offers(context, nina, now=later)] == ["Analyse"]
    # Nina lets the time pass: omar is suggested, then asked; omar declines: nobody is left.
    advance_transfers(context, later + timedelta(days=30))
    assert read_transfer(context, alice, DECK, deck).suggested == "omar"
    advance_transfers(context, later + timedelta(days=37))
    (to_omar,) = my_offers(context, omar, now=later + timedelta(days=37))
    answer(context, omar, to_omar.id, accept=False, now=later + timedelta(days=37))
    assert read_transfer(context, alice, DECK, deck) is None
    assert NotificationKind.TRANSFER_ENDED in kinds(context, alice)
    assert read_deck(context, alice, deck, now=LATER).creator is None


@pytest.mark.parametrize("held", ["public deck", "deck read only", "card alone"])
def test_handing_over_a_tag_gives_nothing_on_what_its_creator_does_not_manage(
    context: Context, alice: UUID, sam: UUID, held: str
) -> None:
    """#43, D-39: the same rule as sharing it, checked when the role changes hands."""
    nina = account(context, "nina_p")
    deck = new_deck(context, alice, "Analyse")
    (card,) = cards_in(context, alice, deck, 1)
    if held == "public deck":
        publish(context, alice, deck, public_tags=[], language=None, now=NOW)
    elif held == "deck read only":
        give(context, alice, deck, "sam_k", Right.READ)
    else:
        share(context, alice, TargetKind.CARD, card, "sam_k", Right.READ, now=NOW)
    mine = new_deck(context, sam, "Probas")
    label = tag(context, sam, mine)
    offer(context, sam, TargetKind.LABEL, label, "nina_p", now=NOW)
    # Once the offer is made: checking only then would miss it.
    if held == "card alone":
        label_card(context, sam, card, ["Maths"], now=NOW)
    else:
        label_deck(context, sam, deck, ["Maths"], now=NOW)

    (offered,) = my_offers(context, nina, now=NOW)
    with pytest.raises(Refused, match="transfer_label_holds_others"):
        answer(context, nina, offered.id, accept=True, now=NOW)
    if held == "card alone":
        with pytest.raises(Forbidden):
            readable(context, sam, card, Right.EDIT)
        with pytest.raises(NotFound):
            readable(context, nina, card, Right.READ)
    else:
        assert read_deck(context, sam, deck, now=NOW).right is Right.READ
    with pytest.raises(NotFound):
        read_deck(context, nina, mine, now=NOW)
    with pytest.raises(Refused, match="label_holds_others"):
        offer(context, sam, TargetKind.LABEL, label, "nina_p", now=NOW)


def test_handing_over_a_tag_on_my_own_decks(context: Context, alice: UUID, sam: UUID) -> None:
    label = tag(context, alice, new_deck(context, alice, "Analyse"))
    offer(context, alice, TargetKind.LABEL, label, "sam_k", now=NOW)
    (offered,) = my_offers(context, sam, now=NOW)
    answer(context, sam, offered.id, accept=True, now=NOW)
    assert decks_in(context, sam, label) == decks_in(context, alice, label) == ["Analyse"]


def test_handing_over_a_tag_on_a_deck_of_mine_about_to_be_deleted(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """#43: it can only be read any more, but it is still its creator's."""
    deck = new_deck(context, alice, "Analyse")
    label = tag(context, alice, deck)
    delete_later(context, alice, deck, now=NOW)
    offer(context, alice, TargetKind.LABEL, label, "sam_k", now=NOW)
    (offered,) = my_offers(context, sam, now=NOW)
    answer(context, sam, offered.id, accept=True, now=NOW)


def readable(context: Context, person: UUID, card: UUID, right: Right) -> None:
    with context.database.read() as session:
        readable_card(session, person, card, right)
