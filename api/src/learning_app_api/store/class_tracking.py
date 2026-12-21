"""Who teaches a group, who stopped sharing, and the decks given to the group. Decides
nothing."""

from datetime import date, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from learning_app_api.domain.review.history import Past
from learning_app_api.domain.review.schedule import Grade, Progress
from learning_app_api.store.tables import (
    Card,
    Deck,
    Grant,
    GroupTeacher,
    LabelItem,
    ProgressStop,
    Rating,
)


def teachers_of(session: Session, group_id: UUID) -> list[UUID]:
    return list(
        session.scalars(
            select(GroupTeacher.user_id)
            .where(GroupTeacher.group_id == group_id)
            .order_by(GroupTeacher.declared_at)
        )
    )


def declare(session: Session, group_id: UUID, person: UUID, now: datetime) -> bool:
    """False: already declared."""
    if session.get(GroupTeacher, (group_id, person)):
        return False
    session.add(GroupTeacher(group_id=group_id, user_id=person, declared_at=now))
    return True


def withdraw(session: Session, group_id: UUID, person: UUID) -> None:
    found = session.get(GroupTeacher, (group_id, person))
    if found:
        session.delete(found)


def stopped_in(session: Session, group_id: UUID) -> set[UUID]:
    return set(
        session.scalars(select(ProgressStop.user_id).where(ProgressStop.group_id == group_id))
    )


def set_sharing(session: Session, group_id: UUID, person: UUID, share: bool, now: datetime) -> None:
    found = session.get(ProgressStop, (group_id, person))
    if share and found:
        session.delete(found)
    elif not share and not found:
        session.add(ProgressStop(group_id=group_id, user_id=person, stopped_at=now))


def group_decks(session: Session, group_id: UUID) -> list[Deck]:
    """Given to the group, directly or in a folder given to it. Not those in a trash."""
    direct = select(Grant.deck_id).where(Grant.group_id == group_id, Grant.deck_id.is_not(None))
    folders = select(Grant.label_id).where(Grant.group_id == group_id, Grant.label_id.is_not(None))
    in_folders = select(LabelItem.deck_id).where(
        LabelItem.label_id.in_(folders), LabelItem.deck_id.is_not(None)
    )
    return list(
        session.scalars(
            select(Deck)
            .where(Deck.id.in_(direct) | Deck.id.in_(in_folders), Deck.erase_at.is_(None))
            .order_by(Deck.name, Deck.id)
        )
    )


def history_of(
    session: Session, person: UUID, deck_ids: list[UUID]
) -> dict[tuple[UUID, str], list[Past]]:
    """The kept ratings on the cards of these decks, oldest first."""
    rows = session.scalars(
        select(Rating)
        .join(Card, Card.id == Rating.card_id)
        .where(Rating.user_id == person, Card.deck_id.in_(deck_ids))
        .order_by(Rating.rated_at)
    )
    found: dict[tuple[UUID, str], list[Past]] = {}
    for row in rows:
        before = _progress(row.before) if row.before else None
        found.setdefault((row.card_id, row.part), []).append(
            Past(row.rated_at, Grade(row.grade), before)
        )
    return found


def _progress(saved: dict[str, str | float | None]) -> Progress:
    again_at = saved["again_at"]
    return Progress(
        float(saved["stability"]),  # type: ignore[arg-type]
        float(saved["difficulty"]),  # type: ignore[arg-type]
        date.fromisoformat(str(saved["reviewed_on"])),
        date.fromisoformat(str(saved["due_on"])),
        datetime.fromisoformat(str(again_at)) if again_at else None,
    )
