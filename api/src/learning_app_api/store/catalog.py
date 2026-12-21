"""Public decks and their public tags. Decides nothing."""

from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import (
    Card,
    Deck,
    DeckPrivateGrace,
    DeckPublication,
    PublicTag,
    ReviewSource,
    User,
)


def find_publication(session: Session, deck_id: UUID) -> DeckPublication | None:
    return session.get(DeckPublication, deck_id)


def publish(
    session: Session, deck_id: UUID, *, by: UUID, language: str | None, now: datetime
) -> DeckPublication:
    found = find_publication(session, deck_id)
    if found is None:
        found = DeckPublication(deck_id=deck_id, published_at=now, published_by=by)
        session.add(found)
    found.language = language
    grace = session.get(DeckPrivateGrace, deck_id)
    if grace:
        session.delete(grace)
    session.flush()
    return found


def unpublish(session: Session, deck_id: UUID, until: datetime | None) -> None:
    found = find_publication(session, deck_id)
    if found:
        session.delete(found)
    if until is not None:
        session.merge(DeckPrivateGrace(deck_id=deck_id, until=until))


def published_ids(session: Session) -> set[UUID]:
    return set(
        session.scalars(
            select(DeckPublication.deck_id)
            .join(Deck, Deck.id == DeckPublication.deck_id)
            .where(Deck.erase_at.is_(None))
        )
    )


def in_grace(session: Session, deck_ids: Iterable[UUID], now: datetime) -> set[UUID]:
    return set(
        session.scalars(
            select(DeckPrivateGrace.deck_id).where(
                DeckPrivateGrace.deck_id.in_(list(deck_ids)), DeckPrivateGrace.until > now
            )
        )
    )


def delete_graces_before(session: Session, now: datetime) -> int:
    return session.execute(delete(DeckPrivateGrace).where(DeckPrivateGrace.until <= now)).rowcount


def catalog(session: Session) -> list[tuple[Deck, DeckPublication, str | None, int]]:
    """Every public deck not in a trash: its publication, its creator's pseudonym, its cards."""
    cards = select(Card.deck_id, func.count().label("count")).group_by(Card.deck_id).subquery()
    rows = session.execute(
        select(Deck, DeckPublication, User.pseudonym, func.coalesce(cards.c.count, 0))
        .join(DeckPublication, DeckPublication.deck_id == Deck.id)
        .join(User, User.id == Deck.creator_id)
        .outerjoin(cards, cards.c.deck_id == Deck.id)
        .where(Deck.erase_at.is_(None))
        .order_by(DeckPublication.published_at.desc(), Deck.id)
    )
    return [(deck, publication, pseudonym, count) for deck, publication, pseudonym, count in rows]


def tags_of_decks(session: Session, deck_ids: list[UUID]) -> dict[UUID, list[PublicTag]]:
    found: dict[UUID, list[PublicTag]] = {}
    for tag in session.scalars(
        select(PublicTag).where(PublicTag.deck_id.in_(deck_ids)).order_by(PublicTag.name)
    ):
        found.setdefault(tag.deck_id, []).append(tag)
    return found


def tag_counts(session: Session) -> list[tuple[str, str, int]]:
    """The public tags of public decks: key, a name, how many decks."""
    rows = session.execute(
        select(PublicTag.key, func.min(PublicTag.name), func.count())
        .join(DeckPublication, DeckPublication.deck_id == PublicTag.deck_id)
        .join(Deck, Deck.id == PublicTag.deck_id)
        .where(Deck.erase_at.is_(None))
        .group_by(PublicTag.key)
    )
    return [(key, name, count) for key, name, count in rows]


def adders_of(session: Session, deck_id: UUID) -> set[UUID]:
    """Who added this deck to their reviews."""
    return set(session.scalars(select(ReviewSource.user_id).where(ReviewSource.deck_id == deck_id)))
