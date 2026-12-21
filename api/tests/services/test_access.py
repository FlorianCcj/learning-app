"""What a person reaches. The paths themselves are tested with sharing, folders and groups."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.services.access import readable_deck, require_account
from learning_app_api.services.context import AccountRequired, Context, Forbidden, NotFound
from learning_app_api.services.sharing import TargetKind, share


def test_an_account_is_required_and_a_guest_is_not_one(
    context: Context, alice: UUID, lea: UUID
) -> None:
    with context.database.read() as session:
        assert require_account(session, alice).id == alice
        for nobody in (None, lea):
            with pytest.raises(AccountRequired):
                require_account(session, nobody)


def test_without_enough_right_the_deck_does_not_exist(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice, "Analyse")
    with context.database.read() as session, pytest.raises(NotFound):
        readable_deck(session, sam, deck)
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.READ, now=NOW)
    with context.database.read() as session:
        assert readable_deck(session, sam, deck).id == deck
        with pytest.raises(Forbidden):
            readable_deck(session, sam, deck, Right.EDIT)
