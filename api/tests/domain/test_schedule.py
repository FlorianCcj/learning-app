"""CA-05: when a card comes back after each grade (D-50, D-58, D-128)."""

from datetime import UTC, date, datetime, timedelta
from itertools import pairwise, product

import pytest

from learning_app_api.domain.review.schedule import Grade, Progress, Rules, is_due, rate

RULES = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.9)
NOON = datetime(2026, 12, 20, 12, tzinfo=UTC)
TODAY = date(2026, 12, 20)
AGAIN, HARD, GOOD, EASY = Grade


def days(progress: Progress) -> int:
    return (progress.due_on - progress.reviewed_on).days


def at(day: date) -> datetime:
    return datetime(day.year, day.month, day.day, 12, tzinfo=UTC)


def known(*grades: Grade) -> Progress:
    """A card graded on each of its due days."""
    progress = None
    for grade in grades:
        progress = rate(progress, grade, now=at(progress.due_on) if progress else NOON, rules=RULES)
    assert progress
    return progress


@pytest.mark.parametrize(
    "before",
    [None, *(known(*grades) for size in (1, 2, 3) for grades in product(Grade, repeat=size))],
)
def test_from_the_same_state_cards_come_back_in_the_order_of_the_grades(before) -> None:
    now = at(before.due_on) if before else NOON
    after = {grade: rate(before, grade, now=now, rules=RULES) for grade in Grade}

    assert after[AGAIN].again_at == now + timedelta(minutes=10)
    assert [after[grade].again_at for grade in (HARD, GOOD, EASY)] == [None] * 3
    assert all(
        first.due_on < then.due_on
        for first, then in pairwise(after[grade] for grade in (HARD, GOOD, EASY))
    )
    previous = days(before) if before else 0
    assert days(after[GOOD]) > previous
    assert days(after[EASY]) > previous


@pytest.mark.parametrize("grade", [GOOD, EASY])
def test_the_interval_keeps_growing_for_years(grade: Grade) -> None:
    progress = known(HARD)
    for _ in range(12):
        longer = rate(progress, grade, now=at(progress.due_on), rules=RULES)
        assert days(longer) > days(progress)
        progress = longer


def test_the_same_grade_always_gives_the_same_day() -> None:
    assert known(GOOD, GOOD, HARD) == known(GOOD, GOOD, HARD)


def test_only_the_first_grade_of_the_day_changes_the_rhythm() -> None:
    first = rate(None, AGAIN, now=NOON, rules=RULES)
    later = rate(first, GOOD, now=NOON + timedelta(minutes=10), rules=RULES)

    assert later.again_at is None
    assert (later.due_on, later.stability, later.difficulty) == (
        first.due_on,
        first.stability,
        first.difficulty,
    )


def test_a_card_failed_twice_comes_back_twice() -> None:
    first = rate(None, AGAIN, now=NOON, rules=RULES)
    later = NOON + timedelta(minutes=10)

    assert rate(first, AGAIN, now=later, rules=RULES).again_at == later + timedelta(minutes=10)


def test_a_card_reviewed_early_keeps_its_rhythm() -> None:
    progress = known(GOOD, GOOD)

    assert (
        rate(progress, EASY, now=at(progress.due_on - timedelta(days=1)), rules=RULES) == progress
    )


def test_a_card_is_due_from_its_day_and_until_it_is_graded() -> None:
    progress = known(GOOD)

    assert not is_due(progress, now=at(progress.due_on - timedelta(days=1)), rules=RULES)
    assert is_due(progress, now=at(progress.due_on), rules=RULES)
    assert is_due(progress, now=at(progress.due_on + timedelta(days=40)), rules=RULES)


def test_a_failed_card_is_due_again_the_same_day_after_its_wait() -> None:
    failed = rate(None, AGAIN, now=NOON, rules=RULES)

    assert not is_due(failed, now=NOON + timedelta(minutes=9), rules=RULES)
    assert is_due(failed, now=NOON + timedelta(minutes=10), rules=RULES)


def test_a_night_session_counts_for_the_day_before() -> None:
    """CA-101."""
    before = rate(None, GOOD, now=datetime(2026, 12, 20, 1, 59, tzinfo=UTC), rules=RULES)
    after = rate(None, GOOD, now=datetime(2026, 12, 20, 2, 1, tzinfo=UTC), rules=RULES)

    assert (before.reviewed_on, after.reviewed_on) == (date(2026, 12, 19), TODAY)
    assert after.due_on - before.due_on == timedelta(days=1)


def test_a_short_night_is_still_a_new_day() -> None:
    """The memory model counts days, not blocks of 24 hours."""
    evening = rate(None, GOOD, now=datetime(2026, 12, 20, 22, tzinfo=UTC), rules=RULES)
    morning = datetime(2026, 12, 22, 7, tzinfo=UTC)

    assert rate(evening, GOOD, now=morning, rules=RULES) == rate(
        evening, GOOD, now=datetime(2026, 12, 22, 23, tzinfo=UTC), rules=RULES
    )


def test_remembering_more_means_reviewing_more_often() -> None:
    strict = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.97)
    progress = known(GOOD, GOOD, GOOD)
    now = at(progress.due_on)

    assert (
        rate(progress, EASY, now=now, rules=strict).due_on
        < rate(progress, EASY, now=now, rules=RULES).due_on
    )
