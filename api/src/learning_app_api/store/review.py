from datetime import date, datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from learning_app_api.domain.review.schedule import Grade, Progress
from learning_app_api.store.tables import Card, CardProgress, CardSuspension, Rating, User

# What there is to review in a front/back card (D-147).
FRONT = "front"


def progress_in(
    session: Session, person: UUID, deck_ids: list[UUID]
) -> tuple[dict[UUID, Progress], set[UUID]]:
    """The progress on each card that was reviewed, and the cards whose last grade was "again".
    A grade too old to be kept (D-138) is not there any more: by then the card is fragile anyway,
    because it is probably forgotten."""
    rows = session.execute(
        select(CardProgress, Rating.grade)
        .join(Card, Card.id == CardProgress.card_id)
        .outerjoin(
            Rating,
            (Rating.user_id == CardProgress.user_id) & (Rating.id == CardProgress.rating_id),
        )
        .where(CardProgress.user_id == person, Card.deck_id.in_(deck_ids))
    ).all()
    return (
        {row.card_id: _progress(row) for row, _ in rows},
        {row.card_id for row, grade in rows if grade == Grade.AGAIN},
    )


def find_progress(session: Session, person: UUID, card_id: UUID) -> tuple[Progress, UUID] | None:
    """The progress, and the rating that led to it."""
    row = session.get(CardProgress, (person, card_id, FRONT))
    return (_progress(row), row.rating_id) if row else None


def has_progress(session: Session, person: UUID) -> bool:
    return (
        session.scalar(select(CardProgress.card_id).where(CardProgress.user_id == person).limit(1))
        is not None
    )


def find_rating(session: Session, person: UUID, rating_id: UUID) -> Rating | None:
    return session.get(Rating, (person, rating_id))


def add_rating(
    session: Session,
    person: UUID,
    rating_id: UUID,
    *,
    card_id: UUID,
    grade: Grade,
    after: Progress,
    now: datetime,
) -> None:
    """Keeps the rating and the progress it leads to."""
    before = session.get(CardProgress, (person, card_id, FRONT))
    session.add(
        Rating(
            user_id=person,
            id=rating_id,
            card_id=card_id,
            part=FRONT,
            grade=int(grade),
            rated_at=now,
            before=_dump(before) if before else None,
        )
    )
    row = before or CardProgress(user_id=person, card_id=card_id, part=FRONT)
    row.stability, row.difficulty = after.stability, after.difficulty
    row.reviewed_on, row.due_on = after.reviewed_on, after.due_on
    row.again_at, row.rating_id = after.again_at, rating_id
    session.add(row)
    session.flush()


def take_back(session: Session, rating: Rating) -> None:
    """Puts the progress back as it was before this rating, and forgets the rating."""
    row = session.get_one(CardProgress, (rating.user_id, rating.card_id, rating.part))
    if rating.before is None:
        session.delete(row)
    else:
        _load(row, rating.before)
    session.delete(rating)
    session.flush()


def delete_progress(session: Session, person: UUID, card_id: UUID) -> None:
    session.execute(
        delete(CardProgress).where(CardProgress.user_id == person, CardProgress.card_id == card_id)
    )


def suspended_in(session: Session, person: UUID, deck_ids: list[UUID]) -> set[UUID]:
    return set(
        session.scalars(
            select(CardSuspension.card_id)
            .join(Card, Card.id == CardSuspension.card_id)
            .where(CardSuspension.user_id == person, Card.deck_id.in_(deck_ids))
        )
    )


def suspend(session: Session, person: UUID, card_id: UUID, *, now: datetime) -> None:
    if session.get(CardSuspension, (person, card_id)) is None:
        session.add(CardSuspension(user_id=person, card_id=card_id, created_at=now))


def resume(session: Session, person: UUID, card_id: UUID) -> None:
    session.execute(
        delete(CardSuspension).where(
            CardSuspension.user_id == person, CardSuspension.card_id == card_id
        )
    )


def find_new_cards_per_session(session: Session, person: UUID) -> int | None:
    return session.scalar(select(User.new_cards_per_session).where(User.id == person))


def save_new_cards_per_session(session: Session, person: UUID, count: int) -> None:
    session.get_one(User, person).new_cards_per_session = count


def _progress(row: CardProgress) -> Progress:
    return Progress(row.stability, row.difficulty, row.reviewed_on, row.due_on, row.again_at)


def _dump(row: CardProgress) -> dict[str, str | float | None]:
    return {
        "stability": row.stability,
        "difficulty": row.difficulty,
        "reviewed_on": row.reviewed_on.isoformat(),
        "due_on": row.due_on.isoformat(),
        "again_at": row.again_at.isoformat() if row.again_at else None,
        "rating_id": str(row.rating_id),
    }


def _load(row: CardProgress, saved: dict[str, str | float | None]) -> None:
    row.stability, row.difficulty = float(saved["stability"]), float(saved["difficulty"])
    row.reviewed_on = date.fromisoformat(saved["reviewed_on"])
    row.due_on = date.fromisoformat(saved["due_on"])
    row.again_at = datetime.fromisoformat(saved["again_at"]) if saved["again_at"] else None
    row.rating_id = UUID(saved["rating_id"])
