from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import Card, Deck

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


def find_card(session: Session, card_id: UUID) -> Card | None:
    return session.get(Card, card_id)


def cards_of(session: Session, deck: Deck) -> list[Card]:
    return list(session.scalars(select(Card).where(Card.deck_id == deck.id).order_by(Card.id)))
