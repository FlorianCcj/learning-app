from datetime import datetime
from itertools import batched
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import Card, Deck

# SQLite limits the number of values in a query.
IDS_PER_QUERY = 500

# Identifiers are in order of creation (UUID version 7).


def add_deck(session: Session, creator_id: UUID, name: str, *, now: datetime) -> Deck:
    deck = Deck(creator_id=creator_id, name=name, created_at=now)
    session.add(deck)
    session.flush()
    return deck


def find_deck(session: Session, deck_id: UUID) -> Deck | None:
    return session.get(Deck, deck_id)


def decks_within_reach(session: Session, person: UUID) -> list[Deck]:
    """The decks to which a path leads from this person, the newest first."""
    return list(
        session.scalars(select(Deck).where(Deck.creator_id == person).order_by(Deck.id.desc()))
    )


def count_cards(session: Session, deck_ids: list[UUID]) -> dict[UUID, int]:
    """Only holds the decks that have cards."""
    counts = session.execute(
        select(Card.deck_id, func.count()).where(Card.deck_id.in_(deck_ids)).group_by(Card.deck_id)
    )
    return {deck_id: count for deck_id, count in counts}


def add_card(
    session: Session, deck: Deck, creator_id: UUID, *, front: str, back: str, now: datetime
) -> Card:
    card = Card(deck_id=deck.id, creator_id=creator_id, front=front, back=back, created_at=now)
    session.add(card)
    session.flush()
    return card


def add_cards(
    session: Session, deck: Deck, creator_id: UUID, faces: list[tuple[str, str]], *, now: datetime
) -> None:
    session.add_all(
        Card(deck_id=deck.id, creator_id=creator_id, front=front, back=back, created_at=now)
        for front, back in faces
    )


def faces_of(session: Session, deck: Deck) -> list[tuple[str, str]]:
    rows = session.execute(select(Card.front, Card.back).where(Card.deck_id == deck.id))
    return [(front, back) for front, back in rows]


def decks_of_cards(session: Session, deck_ids: list[UUID]) -> dict[UUID, UUID]:
    """The deck of each card, in the order in which the cards were created."""
    rows = session.execute(
        select(Card.id, Card.deck_id).where(Card.deck_id.in_(deck_ids)).order_by(Card.id)
    )
    return {card_id: deck_id for card_id, deck_id in rows}


def find_cards(session: Session, card_ids: list[UUID]) -> dict[UUID, Card]:
    found: dict[UUID, Card] = {}
    for some in batched(card_ids, IDS_PER_QUERY, strict=False):
        found |= {card.id: card for card in session.scalars(select(Card).where(Card.id.in_(some)))}
    return found


def find_card(session: Session, card_id: UUID) -> Card | None:
    return session.get(Card, card_id)


def cards_of(session: Session, deck: Deck) -> list[Card]:
    return list(session.scalars(select(Card).where(Card.deck_id == deck.id).order_by(Card.id)))
