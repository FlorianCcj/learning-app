from collections.abc import Iterable
from datetime import datetime
from itertools import batched
from uuid import UUID

from sqlalchemy import ColumnElement, CursorResult, case, func, select
from sqlalchemy import delete as delete_rows
from sqlalchemy.orm import Session

from learning_app_api.domain.cards.content import Content, Kind, parts_of
from learning_app_api.store.tables import Card, CardDeletion, CardEditor, Deck

# SQLite limits the number of values in a query.
IDS_PER_QUERY = 500

# Identifiers are in order of creation (UUID version 7).


def add_deck(
    session: Session, creator_id: UUID, name: str, *, copied_from: str | None = None, now: datetime
) -> Deck:
    deck = Deck(creator_id=creator_id, name=name, copied_from=copied_from, created_at=now)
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


def deleted_by(session: Session, person: UUID) -> list[Deck]:
    """The first to be erased first."""
    query = select(Deck).where(Deck.creator_id == person, Deck.erase_at.is_not(None))
    return list(session.scalars(query.order_by(Deck.erase_at, Deck.id)))


def erase_decks(session: Session, now: datetime) -> int:
    found: CursorResult = session.execute(delete_rows(Deck).where(Deck.erase_at <= now))
    return found.rowcount


def editors_of(session: Session, deck: Deck) -> dict[UUID, set[UUID]]:
    """Who changed each card, besides its creator."""
    rows = session.execute(
        select(CardEditor.card_id, CardEditor.user_id)
        .join(Card, Card.id == CardEditor.card_id)
        .where(Card.deck_id == deck.id)
    )
    found: dict[UUID, set[UUID]] = {}
    for card_id, person in rows:
        found.setdefault(card_id, set()).add(person)
    return found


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
    rows = session.execute(
        select(Card.kind, Card.front, Card.back).where(Card.deck_id == deck.id).order_by(Card.id)
    )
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


def put_aside(session: Session, card: Card, person: UUID, *, now: datetime) -> None:
    card.deleted_at = now
    session.add(CardDeletion(card_id=card.id, user_id=person))


def put_back(session: Session, person: UUID, card_id: UUID, since: datetime) -> bool:
    """False if this person did not delete this card, or too long ago."""
    query = (
        select(Card)
        .join(CardDeletion, CardDeletion.card_id == Card.id)
        .where(Card.id == card_id, CardDeletion.user_id == person, Card.deleted_at >= since)
    )
    card = session.scalar(query.execution_options(with_deleted=True))
    if card is None:
        return False
    card.deleted_at = None
    session.execute(delete_rows(CardDeletion).where(CardDeletion.card_id == card_id))
    return True


def erase_cards(session: Session, before: datetime) -> int:
    found: CursorResult = session.execute(delete_rows(Card).where(Card.deleted_at < before))
    return found.rowcount


def add_editor(session: Session, card_id: UUID, person: UUID, *, now: datetime) -> None:
    if session.get(CardEditor, (card_id, person)) is None:
        session.add(CardEditor(card_id=card_id, user_id=person, created_at=now))
