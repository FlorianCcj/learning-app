from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right, effective_right
from learning_app_api.domain.cards.text import TextRefused, clean_line, clean_text
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.sessions import open_guest_session
from learning_app_api.store import decks as store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck


@dataclass(frozen=True)
class DeckSummary:
    id: UUID
    name: str
    card_count: int


@dataclass(frozen=True)
class CardContent:
    id: UUID
    front: str
    back: str
    # For the person who asks: they set it aside; they already reviewed it.
    suspended: bool = False
    started: bool = False


@dataclass(frozen=True)
class CreatedDeck:
    deck: DeckSummary
    # Set when this deck opened a session without an account: the browser must keep it.
    new_session: str | None


def create_deck(context: Context, person: UUID | None, name: str, *, now: datetime) -> CreatedDeck:
    """The first deck of a visitor opens their session: a simple visit writes nothing."""
    name = _accepted(clean_line, "name", name, context.settings.deck_name_max_chars)
    token = None
    with context.database.write() as session:
        if person is None:
            person, token = open_guest_session(context, session, now=now)
        deck = store.add_deck(session, person, name, now=now)
        return CreatedDeck(DeckSummary(deck.id, deck.name, card_count=0), token)


def list_decks(context: Context, person: UUID | None) -> list[DeckSummary]:
    if person is None:
        return []
    with context.database.read() as session:
        decks = readable_decks(session, person)
        counts = store.count_cards(session, [deck.id for deck in decks])
        return [DeckSummary(deck.id, deck.name, counts.get(deck.id, 0)) for deck in decks]


def read_deck(context: Context, person: UUID | None, deck_id: UUID) -> DeckSummary:
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        count = store.count_cards(session, [deck.id]).get(deck.id, 0)
        return DeckSummary(deck.id, deck.name, count)


def list_cards(context: Context, person: UUID | None, deck_id: UUID) -> list[CardContent]:
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        started, _ = review_store.progress_in(session, person, [deck.id])
        suspended = review_store.suspended_in(session, person, [deck.id])
        return [
            CardContent(card.id, card.front, card.back, card.id in suspended, card.id in started)
            for card in store.cards_of(session, deck)
        ]


def add_card(
    context: Context, person: UUID | None, deck_id: UUID, *, front: str, back: str, now: datetime
) -> CardContent:
    limit = context.settings.card_field_max_chars
    with context.database.write() as session:
        deck = readable_deck(session, person, deck_id)
        front = _accepted(clean_text, "front", front, limit)
        back = _accepted(clean_text, "back", back, limit)
        return _content(store.add_card(session, deck, person, front=front, back=back, now=now))


def readable_decks(session: Session, person: UUID) -> list[Deck]:
    return [deck for deck in store.decks_within_reach(session, person) if _right(person, deck)]


def readable_deck(session: Session, person: UUID | None, deck_id: UUID) -> Deck:
    """Same refusal for a deck that does not exist and for one that is not theirs, so that
    nobody learns which identifiers are in use."""
    deck = store.find_deck(session, deck_id)
    if deck is None or _right(person, deck) is None:
        raise NotFound("deck_not_found")
    return deck


def _right(person: UUID | None, deck: Deck) -> Right | None:
    return effective_right(person, creator_id=deck.creator_id)


def _accepted(clean, field: str, text: str, limit: int) -> str:
    try:
        return clean(text, max_chars=limit)
    except TextRefused as refusal:
        too_long = refusal.problem is refusal.problem.TOO_LONG
        raise Refused(f"{field}_{refusal.problem}", limit=limit if too_long else None) from None


def _content(card: Card) -> CardContent:
    return CardContent(card.id, card.front, card.back)
