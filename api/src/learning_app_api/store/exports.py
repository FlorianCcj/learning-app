"""What a person takes away (D-25, CA-52): only what is theirs. Decides nothing."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import (
    Card,
    CardProgress,
    Deck,
    Label,
    LabelItem,
    Membership,
    Rating,
    Report,
)


def decks_created_by(session: Session, person: UUID) -> list[Deck]:
    return list(
        session.scalars(select(Deck).where(Deck.creator_id == person).order_by(Deck.created_at))
    )


def cards_in(session: Session, deck_ids: list[UUID]) -> list[Card]:
    if not deck_ids:
        return []
    return list(
        session.scalars(
            select(Card).where(Card.deck_id.in_(deck_ids)).order_by(Card.created_at, Card.id)
        )
    )


def my_label_items(session: Session, person: UUID) -> list[tuple[str, UUID | None, UUID | None]]:
    """The names of my own labels, with the deck or the card that carries each."""
    rows = session.execute(
        select(Label.name, LabelItem.deck_id, LabelItem.card_id)
        .join(LabelItem, LabelItem.label_id == Label.id)
        .where(Label.creator_id == person)
    )
    return [(name, deck_id, card_id) for name, deck_id, card_id in rows]


def my_labels(session: Session, person: UUID) -> list[Label]:
    return list(
        session.scalars(select(Label).where(Label.creator_id == person).order_by(Label.name))
    )


def my_progress(session: Session, person: UUID) -> list[tuple[CardProgress, str]]:
    rows = session.execute(
        select(CardProgress, Deck.name)
        .join(Card, Card.id == CardProgress.card_id)
        .join(Deck, Deck.id == Card.deck_id)
        .where(CardProgress.user_id == person)
        .order_by(CardProgress.due_on)
    )
    return [(progress, name) for progress, name in rows]


def my_ratings(session: Session, person: UUID) -> list[Rating]:
    return list(
        session.scalars(select(Rating).where(Rating.user_id == person).order_by(Rating.rated_at))
    )


def my_groups(session: Session, person: UUID) -> list[str]:
    """The names only: the other members stay out of my file."""
    return list(
        session.scalars(
            select(Label.name)
            .join(Membership, Membership.group_id == Label.id)
            .where(Membership.user_id == person)
            .order_by(Label.name)
        )
    )


def my_reports(session: Session, person: UUID) -> list[Report]:
    return list(
        session.scalars(
            select(Report).where(Report.reporter_id == person).order_by(Report.created_at)
        )
    )
