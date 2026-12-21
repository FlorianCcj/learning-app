"""Copying makes an object of one's own, independent of the original (D-44)."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.services.context import AccountRequired, Context, NotFound
from learning_app_api.services.copies import copy_card, copy_deck
from learning_app_api.services.decks import add_card, list_decks, read_deck
from learning_app_api.services.sharing import TargetKind, share


def test_a_copy_is_mine_and_independent(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    card = add_card(context, alice, deck, front="f", back="b", now=NOW).id
    with pytest.raises(NotFound):
        copy_deck(context, sam, deck, now=NOW)
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.READ, now=NOW)
    copy = copy_deck(context, sam, deck, now=NOW)
    assert read_deck(context, sam, copy, now=NOW).right == Right.CREATE
    with pytest.raises(NotFound):
        read_deck(context, alice, copy, now=NOW)
    into = copy_card(context, sam, card, deck_id=None, deck_name="Mes cartes", now=NOW)
    assert "Mes cartes" in [found.name for found in list_decks(context, sam)]
    assert into != deck


def test_copying_needs_an_account(context: Context, alice: UUID, lea: UUID) -> None:
    """CA-68."""
    deck = new_deck(context, lea, "Brouillon")
    with pytest.raises(AccountRequired):
        copy_deck(context, lea, deck, now=NOW)
