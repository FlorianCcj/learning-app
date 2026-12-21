"""Exams: a date and what to know on that day. The app spreads the work until then (CA-12)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.review.day import review_day
from learning_app_api.domain.review.exam import Plan, days_left, last_round_starts, plan_exam
from learning_app_api.domain.review.session import Counts
from learning_app_api.services.access import readable_deck, readable_decks_among
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.labels import own_label, readable_items
from learning_app_api.services.review import (
    PersonCards,
    Review,
    open_cards,
    open_due,
    person_cards,
    rules_of,
)
from learning_app_api.services.text import accepted
from learning_app_api.store import exams as store
from learning_app_api.store import labels as label_store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck, Exam


@dataclass(frozen=True)
class Load:
    """The work until the exam."""

    card_count: int
    seen_count: int
    new_today: int
    known_today: int
    new_per_day: int
    known_per_day: int


@dataclass(frozen=True)
class ExamSummary:
    id: UUID
    name: str
    exam_on: date
    # 0 on the day itself, negative once it has passed: then there is no load any more.
    days_left: int
    load: Load | None


@dataclass(frozen=True)
class ExamContent:
    summary: ExamSummary
    decks: list[str]
    labels: list[str]


@dataclass(frozen=True)
class ExamReview:
    review: Review
    # Until the last round, a card that its rhythm would bring back after this many days comes
    # back before the exam.
    brought_back_after: int | None


@dataclass(frozen=True)
class _Scope:
    decks: list[Deck]
    alone: list[tuple[Card, Deck]]


def preview_exam(
    context: Context,
    person: UUID | None,
    exam_on: date,
    *,
    deck_ids: list[UUID],
    label_ids: list[UUID],
    now: datetime,
) -> tuple[int, Load]:
    """In how many days, and the work it means."""
    with context.database.read() as session:
        person, deck_ids, label_ids = _accepted_targets(session, person, deck_ids, label_ids)
        left = _accepted_date(context, exam_on, now)
        scope = _scope(session, person, deck_ids, label_ids)
        return left, _load(context, session, person, exam_on, scope, now=now)


def create_exam(
    context: Context,
    person: UUID | None,
    name: str,
    exam_on: date,
    *,
    deck_ids: list[UUID],
    label_ids: list[UUID],
    now: datetime,
) -> UUID:
    with context.database.write() as session:
        person, deck_ids, label_ids = _accepted_targets(session, person, deck_ids, label_ids)
        name = accepted(clean_line, "name", name, context.settings.deck_name_max_chars)
        _accepted_date(context, exam_on, now)
        exam = store.add_exam(
            session, person, name, exam_on, deck_ids=deck_ids, label_ids=label_ids, now=now
        )
        return exam.id


def list_exams(context: Context, person: UUID | None, *, now: datetime) -> list[ExamSummary]:
    if person is None:
        return []
    with context.database.read() as session:
        return [
            _summary(context, session, person, exam, _scope_of(session, person, exam), now=now)
            for exam in store.exams_of(session, person)
        ]


def read_exam(
    context: Context, person: UUID | None, exam_id: UUID, *, now: datetime
) -> ExamContent:
    with context.database.read() as session:
        exam, person = _own_exam(session, person, exam_id)
        deck_ids, label_ids = store.targets_of(session, exam)
        scope = _scope(session, person, deck_ids, label_ids)
        labels = {label.id: label.name for label in label_store.labels_of(session, person)}
        return ExamContent(
            _summary(context, session, person, exam, scope, now=now),
            [deck.name for deck in scope.decks if deck.id in deck_ids],
            [labels[key] for key in label_ids if key in labels],
        )


def delete_exam(context: Context, person: UUID | None, exam_id: UUID) -> None:
    """The cards keep the rhythm they always had."""
    with context.database.write() as session:
        exam, _ = _own_exam(session, person, exam_id)
        session.delete(exam)


def open_exam(
    context: Context,
    person: UUID | None,
    exam_id: UUID,
    *,
    size: int | None = None,
    now: datetime,
) -> ExamReview:
    """The cards of today. Once the date has passed, the ones that are due, as everywhere."""
    with context.database.read() as session:
        exam, person = _own_exam(session, person, exam_id)
        scope = _scope_of(session, person, exam)
        cards = person_cards(session, person, scope.decks, scope.alone)
        left = days_left(exam.exam_on, _today(context, now))
        if left < 0:
            return ExamReview(open_due(context, session, person, cards, size=size, now=now), None)
        plan = _plan(context, session, person, exam.exam_on, cards, now=now)
        review = open_cards(
            context,
            session,
            person,
            cards,
            plan.today[:size],
            next_return=plan.next_return,
            counts=Counts(due=len(plan.today)),
            now=now,
        )
        before_last_round = left > context.settings.exam_final_days
        return ExamReview(review, left if before_last_round else None)


def _own_exam(session: Session, person: UUID | None, exam_id: UUID) -> tuple[Exam, UUID]:
    exam = store.find_exam(session, exam_id)
    if exam is None or person is None or exam.user_id != person:
        raise NotFound("exam_not_found")
    return exam, person


def _accepted_targets(
    session: Session, person: UUID | None, deck_ids: list[UUID], label_ids: list[UUID]
) -> tuple[UUID, list[UUID], list[UUID]]:
    """Each one once, and only what the person can read."""
    if person is None:
        raise AccountRequired
    for deck in deck_ids:
        readable_deck(session, person, deck)
    for label in label_ids:
        own_label(session, person, label)
    if not deck_ids and not label_ids:
        raise Refused("exam_without_target")
    return person, list(dict.fromkeys(deck_ids)), list(dict.fromkeys(label_ids))


def _accepted_date(context: Context, exam_on: date, now: datetime) -> int:
    left = days_left(exam_on, _today(context, now))
    if left < 1:
        raise Refused("exam_date_past")
    if left > context.settings.exam_max_days:
        raise Refused("exam_too_far", limit=context.settings.exam_max_days)
    return left


def _scope_of(session: Session, person: UUID, exam: Exam) -> _Scope:
    return _scope(session, person, *store.targets_of(session, exam))


def _scope(
    session: Session, person: UUID, deck_ids: Iterable[UUID], label_ids: Iterable[UUID]
) -> _Scope:
    """Without what the person can no longer read."""
    decks = readable_decks_among(session, person, deck_ids)
    alone: list[tuple[Card, Deck]] = []
    for label_id in label_ids:
        label = label_store.find_label(session, label_id)
        if label:
            carried, cards = readable_items(session, person, label)
            decks |= {deck.id: deck for deck in carried}
            alone += cards
    return _Scope(list(decks.values()), alone)


def _summary(
    context: Context, session: Session, person: UUID, exam: Exam, scope: _Scope, *, now: datetime
) -> ExamSummary:
    left = days_left(exam.exam_on, _today(context, now))
    load = _load(context, session, person, exam.exam_on, scope, now=now) if left >= 0 else None
    return ExamSummary(exam.id, exam.name, exam.exam_on, left, load)


def _load(
    context: Context, session: Session, person: UUID, exam_on: date, scope: _Scope, *, now: datetime
) -> Load:
    cards = person_cards(session, person, scope.decks, scope.alone)
    plan = _plan(context, session, person, exam_on, cards, now=now)
    return Load(
        card_count=len(cards.progress),
        seen_count=sum(progress is not None for progress in cards.progress.values()),
        new_today=plan.new_today,
        known_today=len(plan.today) - plan.new_today,
        new_per_day=plan.new_per_day,
        known_per_day=plan.known_per_day,
    )


def _plan(
    context: Context,
    session: Session,
    person: UUID,
    exam_on: date,
    cards: PersonCards,
    *,
    now: datetime,
) -> Plan[review_store.Key]:
    settings = context.settings
    today = _today(context, now)
    since = min(today, last_round_starts(exam_on, settings.exam_final_days))
    start = datetime.combine(since, time(settings.day_start_hour_utc), tzinfo=UTC)
    graded, learned = {}, set()
    for key, rated_at, was_new in review_store.ratings_since(session, person, start):
        graded[key] = review_day(rated_at, settings.day_start_hour_utc)
        if was_new and graded[key] == today:
            learned.add(key)
    return plan_exam(
        cards.progress,
        exam_on=exam_on,
        final_days=settings.exam_final_days,
        graded=graded,
        learned_today=learned,
        now=now,
        rules=rules_of(context),
    )


def _today(context: Context, now: datetime) -> date:
    return review_day(now, context.settings.day_start_hour_utc)
