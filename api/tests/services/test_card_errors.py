"""CA-81: reporting a mistake on a card; only those who can correct it read the report."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.services.card_errors import close_error, read_error, report_error
from learning_app_api.services.context import AccountRequired, Context, Forbidden, NotFound
from learning_app_api.services.decks import add_card
from learning_app_api.services.notifications import list_notifications
from learning_app_api.services.sharing import TargetKind, share


def test_a_reader_reports_an_editor_reads_and_closes(
    context: Context, alice: UUID, sam: UUID, lea: UUID
) -> None:
    deck = new_deck(context, alice, "Analyse")
    card = add_card(context, alice, deck, front="f", back="b", now=NOW).id
    with pytest.raises(NotFound):
        report_error(context, sam, card, "Faute", now=NOW)
    with pytest.raises(AccountRequired):
        report_error(context, lea, card, "Faute", now=NOW)
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.READ, now=NOW)
    report_error(context, sam, card, "  Faute  ", now=NOW)
    (told,) = [n for n in list_notifications(context, alice, size=10) if n.target]
    error = read_error(context, alice, told.target[1])
    assert (error.message, error.author, error.closed) == ("Faute", "sam_k", False)
    with pytest.raises(Forbidden):
        read_error(context, sam, error.id)
    close_error(context, alice, error.id, fixed=True, now=NOW)
    assert read_error(context, alice, error.id).closed
