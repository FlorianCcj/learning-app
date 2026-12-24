from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, insert, select
from sqlalchemy.orm import Session

from learning_app_api.domain.labels.names import key_of
from learning_app_api.store.decks import among
from learning_app_api.store.tables import Card, Deck, Label, LabelItem, PublicTag

OBJECTS = "objects"


def find_label(session: Session, label_id: UUID) -> Label | None:
    return session.get(Label, label_id)


def labels_of(session: Session, person: UUID) -> list[Label]:
    return list(
        session.scalars(select(Label).where(Label.creator_id == person, Label.kind == OBJECTS))
    )


def labels_named(
    session: Session, person: UUID, mine: Iterable[Label], names: Iterable[str], *, now: datetime
) -> dict[str, Label]:
    """Among `mine`, those with these names, by key. Creates the ones that are missing."""
    mine = {key_of(label.name): label for label in mine}
    found = {}
    for name in names:
        key = key_of(name)
        if key not in mine:
            mine[key] = Label(kind=OBJECTS, creator_id=person, name=name, created_at=now)
            session.add(mine[key])
        found[key] = mine[key]
    session.flush()
    return found


def add_items(
    session: Session, items: Iterable[tuple[Label, Deck | Card]], person: UUID, *, now: datetime
) -> None:
    """The object must not carry the label yet."""
    rows = [
        {
            "label_id": label.id,
            "deck_id": found.id if isinstance(found, Deck) else None,
            "card_id": found.id if isinstance(found, Card) else None,
            "added_by": person,
            "created_at": now,
        }
        for label, found in items
    ]
    if rows:
        session.execute(insert(LabelItem), rows)


def remove_items(session: Session, label_ids: Iterable[UUID], found: Deck | Card) -> None:
    session.execute(delete(LabelItem).where(LabelItem.label_id.in_(list(label_ids)), _is(found)))


def labels_on(session: Session, found: Deck | Card) -> set[UUID]:
    return set(session.scalars(select(LabelItem.label_id).where(_is(found))))


def labels_by_card(
    session: Session, person: UUID, deck_ids: list[UUID], card_ids: list[UUID]
) -> list[tuple[UUID, UUID, str]]:
    """(card, label, name) for each label of this person on these cards."""
    rows = session.execute(
        select(LabelItem.card_id, Label.id, Label.name)
        .join(Card, Card.id == LabelItem.card_id)
        .join(Label, Label.id == LabelItem.label_id)
        .where(Label.creator_id == person, Label.kind == OBJECTS, among(deck_ids, card_ids))
    )
    return [(card, label, name) for card, label, name in rows]


def remove_items_of_others(session: Session, label: Label) -> None:
    """What someone else than its creator put in."""
    session.execute(
        delete(LabelItem).where(
            LabelItem.label_id == label.id, LabelItem.added_by.is_distinct_from(label.creator_id)
        )
    )


def added_by(session: Session, label_id: UUID) -> dict[UUID, UUID | None]:
    """Who put each deck and each card there."""
    rows = session.execute(
        select(LabelItem.deck_id, LabelItem.card_id, LabelItem.added_by).where(
            LabelItem.label_id == label_id
        )
    )
    return {deck or card: person for deck, card, person in rows}


def items_of(session: Session, label_id: UUID) -> tuple[list[UUID], list[UUID]]:
    """The decks and the cards that carry a label."""
    rows = session.execute(
        select(LabelItem.deck_id, LabelItem.card_id)
        .where(LabelItem.label_id == label_id)
        .order_by(LabelItem.id)
    ).all()
    return [deck for deck, _ in rows if deck], [card for _, card in rows if card]


def count_items(session: Session, label_ids: list[UUID]) -> dict[UUID, int]:
    """Without what is deleted."""
    rows = session.execute(
        select(LabelItem.label_id, func.count())
        .outerjoin(Deck, Deck.id == LabelItem.deck_id)
        .outerjoin(Card, Card.id == LabelItem.card_id)
        .where(LabelItem.label_id.in_(label_ids), Deck.id.is_not(None) | Card.id.is_not(None))
        .group_by(LabelItem.label_id)
    )
    return {label: count for label, count in rows}


def replace_public_tags(session: Session, deck: Deck, names: list[str]) -> None:
    session.execute(delete(PublicTag).where(PublicTag.deck_id == deck.id))
    session.add_all(PublicTag(deck_id=deck.id, key=key_of(name), name=name) for name in names)


def public_tags_of(session: Session, deck: Deck) -> list[str]:
    return list(
        session.scalars(
            select(PublicTag.name).where(PublicTag.deck_id == deck.id).order_by(PublicTag.name)
        )
    )


def _is(found: Deck | Card):
    return (
        LabelItem.deck_id == found.id if isinstance(found, Deck) else LabelItem.card_id == found.id
    )
