"""The cards given one by one, without their deck: a virtual deck, "Cards shared with me"
(D-53)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from learning_app_api.services.access import cards_alone, reach_of
from learning_app_api.services.accounts import require_account
from learning_app_api.services.context import Context
from learning_app_api.services.decks import CardContent, card_contents
from learning_app_api.services.labels import card_labels
from learning_app_api.services.sharing import accept_invitation
from learning_app_api.store import access as access_store
from learning_app_api.store import review as review_store


@dataclass(frozen=True)
class SharedCards:
    cards: list[CardContent]
    # The pseudonym of who created each card, when they have one.
    creators: dict[UUID, str]
    # My labels on each card.
    labels: dict[UUID, list[str]]
    in_review: bool


def list_shared_cards(context: Context, person: UUID | None, *, now: datetime) -> SharedCards:
    """Seeing them accepts the invitations to them."""
    if person is None:
        return SharedCards([], {}, {}, in_review=False)
    with context.database.read() as session:
        cards = cards_alone(session, person)
        invited = {card.id for card in cards} & reach_of(session, person).invited
        names = access_store.pseudonyms(session, {card.creator_id for card in cards})
        found = SharedCards(
            card_contents(context, session, person, [], cards),
            {card.id: names[card.creator_id] for card in cards if card.creator_id in names},
            card_labels(session, person, [], [card.id for card in cards]),
            review_store.reviews_shared_cards(session, person),
        )
    if invited:
        with context.database.write() as session:
            for card in cards_alone(session, person):
                if card.id in invited:
                    accept_invitation(session, person, card, now=now)
    return found


def choose_shared_cards(
    context: Context, person: UUID | None, wanted: bool, *, now: datetime
) -> None:
    with context.database.write() as session:
        require_account(session, person).shared_cards_added_at = now if wanted else None
