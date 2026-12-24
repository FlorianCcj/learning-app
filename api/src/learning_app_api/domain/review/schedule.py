"""When a card comes back (D-50, D-58). FSRS decides the day; a failed card also comes back
within the day. Without its learning steps nor its randomness, so that the return announced
under a grade is the one that applies (D-128)."""

from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from enum import IntEnum
from functools import cache

import fsrs

from learning_app_api.domain.review.day import review_day


class Grade(IntEnum):
    AGAIN = 1
    HARD = 2
    GOOD = 3
    EASY = 4


@dataclass(frozen=True)
class Rules:
    day_start_hour_utc: int
    again_minutes: int
    retention: float
    # Below this probability of remembering it, a card is fragile.
    fragile_below: float = 0.7


@dataclass(frozen=True)
class Progress:
    """Where a person is with a card. A card without progress is new."""

    stability: float
    difficulty: float
    reviewed_on: date
    due_on: date
    # Set while a failed card has to come back within the day.
    again_at: datetime | None = None


def rate(before: Progress | None, grade: Grade, *, now: datetime, rules: Rules) -> Progress:
    """Only the first grade of the day of a new or due card changes its rhythm; any other one
    only says whether it comes back within the day (D-58)."""
    today = review_day(now, rules.day_start_hour_utc)
    again_at = now + timedelta(minutes=rules.again_minutes) if grade is Grade.AGAIN else None
    if before and before.due_on > today:
        return replace(before, again_at=again_at)

    memory = {choice: _remember(before, choice, today, rules) for choice in Grade}
    stability, difficulty, _ = memory[grade]
    days = _spread(before, {choice: found[2] for choice, found in memory.items()})[grade]
    return Progress(stability, difficulty, today, today + timedelta(days=days), again_at)


def is_due(progress: Progress, *, now: datetime, rules: Rules) -> bool:
    failed = progress.again_at is not None and progress.again_at <= now
    return failed or progress.due_on <= review_day(now, rules.day_start_hour_utc)


def returns(before: Progress | None, *, now: datetime, rules: Rules) -> dict[Grade, timedelta]:
    """What to announce under each grade: minutes for a failed card, whole days otherwise."""
    today = review_day(now, rules.day_start_hour_utc)
    after = {grade: rate(before, grade, now=now, rules=rules) for grade in Grade}
    return {
        grade: found.again_at - now if found.again_at else found.due_on - today
        for grade, found in after.items()
    }


def _spread(before: Progress | None, days: dict[Grade, int]) -> dict[Grade, int]:
    """Rounded to whole days, two grades can fall on the same one. Better grades come back
    strictly later, and a success always waits longer than the last time (CA-05)."""
    previous = (before.due_on - before.reviewed_on).days if before else 0
    hard = days[Grade.HARD]
    good = max(days[Grade.GOOD], hard + 1, previous + 1)
    easy = max(days[Grade.EASY], good + 1)
    return {Grade.AGAIN: days[Grade.AGAIN], Grade.HARD: hard, Grade.GOOD: good, Grade.EASY: easy}


def recall(progress: Progress, *, now: datetime, rules: Rules) -> float:
    """The probability of remembering the card today, according to FSRS."""
    today = review_day(now, rules.day_start_hour_utc)
    return _scheduler(rules).get_card_retrievability(_card(progress), _midnight(today))


def _remember(
    before: Progress | None, grade: Grade, today: date, rules: Rules
) -> tuple[float, float, int]:
    """Stability, difficulty and days to wait, according to FSRS."""
    card = _card(before) if before else fsrs.Card(card_id=0)
    moment = _midnight(today)
    after, _ = _scheduler(rules).review_card(card, fsrs.Rating(grade), moment)
    if after.stability is None or after.difficulty is None:
        raise RuntimeError("FSRS gave no memory state")
    return after.stability, after.difficulty, (after.due - moment).days


@cache
def _scheduler(rules: Rules) -> fsrs.Scheduler:
    return fsrs.Scheduler(
        desired_retention=rules.retention,
        learning_steps=(),
        relearning_steps=(),
        enable_fuzzing=False,
    )


def _card(progress: Progress) -> fsrs.Card:
    return fsrs.Card(
        card_id=0,
        state=fsrs.State.Review,
        stability=progress.stability,
        difficulty=progress.difficulty,
        last_review=_midnight(progress.reviewed_on),
    )


def _midnight(day: date) -> datetime:
    """FSRS counts blocks of 24 hours: it is only given the start of days, so that an evening
    then a morning make one day."""
    return datetime.combine(day, time(), tzinfo=UTC)
