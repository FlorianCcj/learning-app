from datetime import date, datetime
from uuid import UUID

from sqlalchemy import CursorResult, delete, distinct, func, select
from sqlalchemy.orm import Session

from learning_app_api.domain.review.schedule import Grade, Progress
from learning_app_api.store.decks import among
from learning_app_api.store.tables import (
    Card,
    CardProgress,
    CardSuspension,
    Deck,
    LabelItem,
    Rating,
    ReviewExclusion,
    ReviewSource,
    SharedSuspension,
    User,
)

# What a person reviews: a card, and the part of it that is asked (D-147).
type Key = tuple[UUID, str]


def progress_in(
    session: Session, person: UUID, deck_ids: list[UUID], card_ids: list[UUID]
) -> tuple[dict[Key, Progress], set[Key]]:
    """The progress on each thing that was reviewed, and those whose last grade was "again".
    A grade too old to be kept (D-138) is not there any more: by then the card is fragile anyway,
    because it is probably forgotten."""
    rows = session.execute(
        select(CardProgress, Rating.grade)
        .join(Card, Card.id == CardProgress.card_id)
        .outerjoin(
            Rating,
            (Rating.user_id == CardProgress.user_id) & (Rating.id == CardProgress.rating_id),
        )
        .where(CardProgress.user_id == person, among(deck_ids, card_ids))
    ).all()
    return (
        {(row.card_id, row.part): _progress(row) for row, _ in rows},
        {(row.card_id, row.part) for row, grade in rows if grade == Grade.AGAIN},
    )


def find_progress(session: Session, person: UUID, key: Key) -> tuple[Progress, UUID] | None:
    """The progress, and the rating that led to it."""
    row = session.get(CardProgress, (person, *key))
    return (_progress(row), row.rating_id) if row else None


def has_progress(session: Session, person: UUID) -> bool:
    return (
        session.scalar(select(CardProgress.card_id).where(CardProgress.user_id == person).limit(1))
        is not None
    )


def find_rating(session: Session, person: UUID, rating_id: UUID) -> Rating | None:
    return session.get(Rating, (person, rating_id))


def ratings_since(
    session: Session, person: UUID, start: datetime
) -> list[tuple[Key, datetime, bool]]:
    """What was graded, when, and whether it was new then. The oldest first."""
    rows = session.scalars(
        select(Rating)
        .where(Rating.user_id == person, Rating.rated_at >= start)
        .order_by(Rating.rated_at)
    )
    return [((row.card_id, row.part), row.rated_at, row.before is None) for row in rows]


def forget_ratings(session: Session, before: datetime) -> int:
    """The progress stays: only the history goes (D-138)."""
    found: CursorResult = session.execute(delete(Rating).where(Rating.rated_at < before))
    return found.rowcount


def add_rating(
    session: Session,
    person: UUID,
    rating_id: UUID,
    *,
    key: Key,
    grade: Grade,
    after: Progress,
    now: datetime,
) -> None:
    """Keeps the rating and the progress it leads to."""
    card_id, part = key
    before = session.get(CardProgress, (person, card_id, part))
    session.add(
        Rating(
            user_id=person,
            id=rating_id,
            card_id=card_id,
            part=part,
            grade=int(grade),
            rated_at=now,
            before=_dump(before) if before else None,
        )
    )
    row = before or CardProgress(user_id=person, card_id=card_id, part=part)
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


def delete_everyones_progress(session: Session, card_id: UUID) -> None:
    session.execute(delete(CardProgress).where(CardProgress.card_id == card_id))


def reviewers_of(session: Session, card_id: UUID) -> set[UUID]:
    return set(session.scalars(select(CardProgress.user_id).where(CardProgress.card_id == card_id)))


def count_reviewers(session: Session, card_ids: list[UUID]) -> int:
    """How many people know at least one of these cards."""
    return session.scalar(
        select(func.count(distinct(CardProgress.user_id))).where(CardProgress.card_id.in_(card_ids))
    )


def suspended_in(
    session: Session, person: UUID, deck_ids: list[UUID], card_ids: list[UUID]
) -> set[UUID]:
    return set(
        session.scalars(
            select(CardSuspension.card_id)
            .join(Card, Card.id == CardSuspension.card_id)
            .where(CardSuspension.user_id == person, among(deck_ids, card_ids))
        )
    )


def suspended_for_all(
    session: Session, deck_ids: list[UUID], card_ids: list[UUID]
) -> dict[UUID, UUID | None]:
    """Each card set aside for everyone, and by whom."""
    rows = session.execute(
        select(SharedSuspension.card_id, SharedSuspension.suspended_by)
        .join(Card, Card.id == SharedSuspension.card_id)
        .where(among(deck_ids, card_ids))
    )
    return {card: by for card, by in rows}


def suspend_for_all(session: Session, person: UUID, card_id: UUID, *, now: datetime) -> None:
    if session.get(SharedSuspension, card_id) is None:
        session.add(SharedSuspension(card_id=card_id, suspended_by=person, created_at=now))


def resume_for_all(session: Session, card_id: UUID) -> None:
    session.execute(delete(SharedSuspension).where(SharedSuspension.card_id == card_id))


def suspend(session: Session, person: UUID, card_id: UUID, *, now: datetime) -> None:
    if session.get(CardSuspension, (person, card_id)) is None:
        session.add(CardSuspension(user_id=person, card_id=card_id, created_at=now))


def resume(session: Session, person: UUID, card_id: UUID) -> None:
    session.execute(
        delete(CardSuspension).where(
            CardSuspension.user_id == person, CardSuspension.card_id == card_id
        )
    )


def reviews_shared_cards(session: Session, person: UUID) -> bool:
    return session.scalar(select(User.shared_cards_added_at).where(User.id == person)) is not None


def chosen_decks(session: Session, person: UUID) -> tuple[set[UUID], set[UUID]]:
    """The decks of others that a person added to their reviews, and those they took out."""
    added = select(ReviewSource.deck_id).where(
        ReviewSource.user_id == person, ReviewSource.deck_id.is_not(None)
    )
    excluded = select(ReviewExclusion.deck_id).where(ReviewExclusion.user_id == person)
    return set(session.scalars(added)), set(session.scalars(excluded))


def decks_in_followed_folders(session: Session, person: UUID) -> dict[UUID, set[UUID]]:
    """The decks in the folders that a person follows, with those folders."""
    followed = select(ReviewSource.label_id).where(
        ReviewSource.user_id == person, ReviewSource.label_id.is_not(None)
    )
    rows = session.execute(
        select(LabelItem.deck_id, LabelItem.label_id).where(
            LabelItem.label_id.in_(followed), LabelItem.deck_id.is_not(None)
        )
    )
    found: dict[UUID, set[UUID]] = {}
    for deck, label in rows:
        found.setdefault(deck, set()).add(label)
    return found


def follows(session: Session, person: UUID, label_id: UUID) -> bool:
    return (
        session.scalar(
            select(ReviewSource.id).where(
                ReviewSource.user_id == person, ReviewSource.label_id == label_id
            )
        )
        is not None
    )


def followers_of(session: Session, label_id: UUID) -> set[UUID]:
    return set(
        session.scalars(select(ReviewSource.user_id).where(ReviewSource.label_id == label_id))
    )


def choose_folder(
    session: Session, person: UUID, label_id: UUID, *, wanted: bool, now: datetime
) -> None:
    session.execute(
        delete(ReviewSource).where(
            ReviewSource.user_id == person, ReviewSource.label_id == label_id
        )
    )
    if wanted:
        session.add(ReviewSource(user_id=person, label_id=label_id, created_at=now))


def choose_deck(
    session: Session, person: UUID, deck: Deck, *, wanted: bool, own: bool, now: datetime
) -> None:
    for table in (ReviewSource, ReviewExclusion):
        session.execute(delete(table).where(table.user_id == person, table.deck_id == deck.id))
    if not wanted:
        session.add(ReviewExclusion(user_id=person, deck_id=deck.id))
    elif not own:
        session.add(ReviewSource(user_id=person, deck_id=deck.id, created_at=now))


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
