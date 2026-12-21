from collections.abc import Iterable
from datetime import datetime
from itertools import batched
from uuid import UUID

from sqlalchemy import ColumnElement, case, func, select
from sqlalchemy.orm import Session

from learning_app_api.domain.cards.content import Content, Kind, parts_of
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


def find_decks(session: Session, deck_ids: list[UUID]) -> list[Deck]:
    return [
        deck
        for some in batched(deck_ids, IDS_PER_QUERY, strict=False)
        for deck in session.scalars(select(Deck).where(Deck.id.in_(some)))
    ]


def decks_among_or_by(session: Session, deck_ids: Iterable[UUID], person: UUID) -> list[Deck]:
    """These decks, and those that this person created. The newest first."""
    own = session.scalars(select(Deck).where(Deck.creator_id == person))
    found = {deck.id: deck for deck in [*own, *find_decks(session, list(deck_ids))]}
    return [found[key] for key in sorted(found, reverse=True)]


def count_cards(session: Session, deck_ids: list[UUID]) -> dict[UUID, int]:
    """Only holds the decks that have cards."""
    counts = session.execute(
        select(Card.deck_id, func.count()).where(Card.deck_id.in_(deck_ids)).group_by(Card.deck_id)
    )
    return {deck_id: count for deck_id, count in counts}


def add_card(
    session: Session, deck: Deck, creator_id: UUID, content: Content, *, now: datetime
) -> Card:
    card = _new_card(deck, creator_id, content, now)
    session.add(card)
    session.flush()
    return card


def add_cards(
    session: Session, deck: Deck, creator_id: UUID, contents: list[Content], *, now: datetime
) -> list[Card]:
    cards = [_new_card(deck, creator_id, content, now) for content in contents]
    session.add_all(cards)
    session.flush()
    return cards


def _new_card(deck: Deck, creator_id: UUID, content: Content, now: datetime) -> Card:
    return Card(
        deck_id=deck.id,
        creator_id=creator_id,
        kind=content.kind,
        front=content.front,
        back=content.back,
        created_at=now,
    )


def content_of(card: Card) -> Content:
    return Content(Kind(card.kind), card.front, card.back)


def contents_of(session: Session, deck: Deck) -> list[Content]:
    rows = session.execute(select(Card.kind, Card.front, Card.back).where(Card.deck_id == deck.id))
    return [Content(Kind(kind), front, back) for kind, front, back in rows]


def outlines(
    session: Session, deck_ids: list[UUID], card_ids: list[UUID]
) -> list[tuple[UUID, UUID, list[str]]]:
    """The cards of these decks and these cards, each one once, in order of creation: the card,
    its deck and what it asks. Only the kind whose parts depend on the text needs it."""
    text = case((Card.kind == Kind.CLOZE, Card.front))
    rows = session.execute(
        select(Card.id, Card.deck_id, Card.kind, text)
        .where(among(deck_ids, card_ids))
        .order_by(Card.id)
    )
    return [(card, deck, parts_of(Kind(kind), front)) for card, deck, kind, front in rows]


def among(deck_ids: list[UUID], card_ids: list[UUID]) -> ColumnElement[bool]:
    """The cards of these decks, and these cards."""
    in_decks = Card.deck_id.in_(deck_ids)
    return in_decks | Card.id.in_(card_ids) if card_ids else in_decks


def delete(session: Session, found: Deck | Card) -> None:
    """With everyone's progress, and for a deck its cards: the database cascades."""
    session.delete(found)


def find_cards(session: Session, card_ids: list[UUID]) -> dict[UUID, Card]:
    found: dict[UUID, Card] = {}
    for some in batched(card_ids, IDS_PER_QUERY, strict=False):
        found |= {card.id: card for card in session.scalars(select(Card).where(Card.id.in_(some)))}
    return found


def find_card(session: Session, card_id: UUID) -> Card | None:
    return session.get(Card, card_id)


def cards_of(session: Session, deck: Deck) -> list[Card]:
    return list(session.scalars(select(Card).where(Card.deck_id == deck.id).order_by(Card.id)))
