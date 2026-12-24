"""CA-55, CA-56, CA-85 to CA-88: deleting one's account, then the successions."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck, rows
from tests.services.test_folders import tag

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.account_deletion import (
    cancel_deletion,
    delete_account,
    erase_accounts,
    is_pending,
    preview,
)
from learning_app_api.services.accounts import read_profile
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.copies import copy_deck
from learning_app_api.services.decks import add_card, list_decks, read_deck
from learning_app_api.services.review import rate_card
from learning_app_api.services.sharing import TargetKind, share
from learning_app_api.services.transfers import advance_transfers, answer, my_offers
from learning_app_api.services.trash import delete_now

DECK, LABEL = TargetKind.DECK, TargetKind.LABEL
GONE = NOW + timedelta(days=30)


def test_cancel_before_the_end_keeps_everything(context: Context, alice: UUID, sam: UUID) -> None:
    """CA-55."""
    deck = new_deck(context, alice, "Analyse")
    card = add_card(context, alice, deck, front="f", back="b", now=NOW).id
    rate_card(context, alice, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    share(context, alice, DECK, deck, "sam_k", Right.EDIT, now=NOW)
    assert delete_account(context, alice, {}, now=NOW) == GONE
    assert is_pending(context, alice)
    assert read_profile(context, alice, now=NOW).erase_at == GONE
    cancel_deletion(context, alice)
    with pytest.raises(NotFound):
        cancel_deletion(context, alice)
    assert erase_accounts(context, GONE) == 0
    assert rows(context, "progress") == 1
    assert read_deck(context, sam, deck, now=GONE).right == Right.EDIT


def test_after_the_delay_the_account_is_erased_and_copies_stay(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-56, CA-88: nobody else reaches the deck: erased; the copy of sam stays."""
    deck = new_deck(context, alice, "Analyse")
    add_card(context, alice, deck, front="f", back="b", now=NOW)
    shared = new_deck(context, alice, "Partagé")
    share(context, alice, DECK, shared, "sam_k", Right.READ, now=NOW)
    copy = copy_deck(context, sam, shared, now=NOW)
    tag(context, alice, deck, "Perso")
    delete_account(context, alice, {}, now=NOW)
    assert erase_accounts(context, GONE - timedelta(seconds=1)) == 0
    assert erase_accounts(context, GONE) == 1
    with context.database.read() as session:
        from learning_app_api.store.tables import User  # noqa: PLC0415

        gone = session.get(User, alice)
        assert (gone.email, gone.pseudonym, gone.google_id) == (None, None, None)
    assert rows(context, "progress") == 0
    assert rows(context, "labels") == 0
    assert {d.name for d in list_decks(context, sam)} >= {"Partagé"}
    assert read_deck(context, sam, copy, now=GONE).right == Right.CREATE
    with pytest.raises(NotFound):
        read_deck(context, sam, deck, now=GONE)


def test_the_designated_owner_comes_first_then_the_next_one(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-85, CA-86: the oldest owner, unless one is designated; no answer: the next one."""
    deck = new_deck(context, alice, "Analyse")
    nina, omar = account(context, "nina"), account(context, "omar")
    share(context, alice, DECK, deck, "omar", Right.READ, now=NOW - timedelta(days=9))
    share(context, alice, DECK, deck, "nina", Right.OWN, now=NOW - timedelta(days=5))
    share(context, alice, DECK, deck, "sam_k", Right.OWN, now=NOW - timedelta(days=1))
    seen = preview(context, alice, now=NOW).objects
    assert [(o.name, o.heirs) for o in seen] == [("Analyse", ["nina", "sam_k", "omar"])]
    with pytest.raises(Refused):
        delete_account(context, alice, {f"deck:{deck}": "personne"}, now=NOW)
    delete_account(context, alice, {f"deck:{deck}": "sam_k"}, now=NOW)
    erase_accounts(context, GONE)
    (offered,) = my_offers(context, sam, now=GONE)
    assert my_offers(context, nina, now=GONE) == []
    # Meanwhile, the deck keeps its rights, and nobody can delete it.
    assert read_deck(context, nina, deck, now=GONE).right == Right.OWN
    with pytest.raises(Forbidden):
        delete_now(context, nina, deck, now=GONE)
    answer(context, sam, offered.id, accept=False, now=GONE)
    (to_nina,) = my_offers(context, nina, now=GONE)
    advance_transfers(context, GONE + timedelta(days=30))
    assert my_offers(context, nina, now=GONE + timedelta(days=30)) == []
    (to_omar,) = my_offers(context, omar, now=GONE + timedelta(days=30))
    answer(context, omar, to_omar.id, accept=True, now=GONE + timedelta(days=30))
    assert read_deck(context, omar, deck, now=GONE + timedelta(days=30)).creator is None
    assert to_nina.name == "Analyse"


def test_nobody_accepts_the_object_is_erased(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    share(context, alice, DECK, deck, "sam_k", Right.READ, now=NOW)
    delete_account(context, alice, {}, now=NOW)
    erase_accounts(context, GONE)
    (offered,) = my_offers(context, sam, now=GONE)
    answer(context, sam, offered.id, accept=False, now=GONE)
    with pytest.raises(NotFound):
        read_deck(context, sam, deck, now=GONE)


def test_a_folder_goes_to_its_moderator_before_its_editor(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-87, with the order of a label."""
    deck = new_deck(context, alice, "Analyse")
    label = tag(context, alice, deck)
    account(context, "nina")
    share(context, alice, LABEL, label, "nina", Right.EDIT, now=NOW - timedelta(days=9))
    share(context, alice, LABEL, label, "sam_k", Right.MANAGE, now=NOW)
    heirs = {o.kind: o.heirs for o in preview(context, alice, now=NOW).objects}
    assert heirs[LABEL] == ["sam_k", "nina"]


def test_cards_written_in_the_deck_of_another_go_to_its_creator(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-88."""
    deck = new_deck(context, sam, "Chimie")
    share(context, sam, DECK, deck, "alice_d", Right.EDIT, now=NOW)
    add_card(context, alice, deck, front="f", back="b", now=NOW)
    delete_account(context, alice, {}, now=NOW)
    erase_accounts(context, GONE)
    with context.database.read() as session:
        from learning_app_api.store.tables import Card  # noqa: PLC0415

        assert [card.creator_id for card in session.query(Card)] == [sam]
