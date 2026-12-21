"""A copy is a new object: it belongs to whoever makes it, starts without progress and does not
follow the original (D-04, D-55)."""

from datetime import datetime
from uuid import UUID

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.services.access import readable_card, readable_deck, readable_decks_among
from learning_app_api.services.accounts import require_account
from learning_app_api.services.context import Context
from learning_app_api.services.text import accepted
from learning_app_api.store import decks as store


def copy_deck(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> UUID:
    with context.database.write() as session:
        me = require_account(session, person)
        deck = readable_deck(session, person, deck_id)
        contents = store.contents_of(session, deck)
        copy = store.add_deck(session, me.id, deck.name, copied_from=deck.name, now=now)
        store.add_cards(session, copy, me.id, contents, now=now)
        return copy.id


def copy_card(
    context: Context,
    person: UUID | None,
    card_id: UUID,
    *,
    deck_id: UUID | None,
    deck_name: str | None,
    now: datetime,
) -> UUID:
    """Into one of the decks that the person can edit, or into a new one. Returns the deck."""
    with context.database.write() as session:
        me = require_account(session, person)
        card, deck = readable_card(session, person, card_id)
        if deck_id:
            into = readable_deck(session, person, deck_id, Right.EDIT)
        else:
            limit = context.settings.deck_name_max_chars
            name = accepted(clean_line, "name", deck_name or "", limit)
            into = store.add_deck(session, me.id, name, now=now)
        # The name of a deck that the person cannot read stays unknown to them.
        shown = deck.id in readable_decks_among(session, person, [deck.id])
        copy = store.add_card(session, into, me.id, store.content_of(card), now=now)
        copy.copied_from = deck.name if shown else ""
        return into.id
