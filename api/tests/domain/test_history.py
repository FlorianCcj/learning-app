from datetime import UTC, date, datetime, timedelta

from learning_app_api.domain.review.history import Past, counts_at, state_at, weeks
from learning_app_api.domain.review.schedule import Grade, Progress, Rules

START = datetime(2026, 9, 1, 8, tzinfo=UTC)
RULES = Rules(2, 10, 0.9, 0.7)
LEARNT = Progress(30.0, 5.0, date(2026, 9, 8), date(2026, 10, 8))


def test_one_point_a_week_since_joining_then_now() -> None:
    now = START + timedelta(days=20)
    assert weeks(START, now, most=53) == [
        START + timedelta(days=7),
        START + timedelta(days=14),
        now,
    ]
    assert weeks(START, START + timedelta(days=1), most=53) == [START + timedelta(days=1)]
    assert len(weeks(START, START + timedelta(days=800), most=53)) == 53


def test_the_state_before_a_rating_is_the_one_it_kept() -> None:
    first = Past(START + timedelta(days=7), Grade.GOOD, None)
    second = Past(START + timedelta(days=14), Grade.AGAIN, LEARNT)
    history = [first, second]
    assert state_at(LEARNT, True, history, START) == (None, False)
    assert state_at(LEARNT, True, history, START + timedelta(days=10)) == (LEARNT, False)
    assert state_at(LEARNT, True, history, START + timedelta(days=15)) == (LEARNT, True)


def test_counts_week_by_week() -> None:
    history = {"a": [Past(START + timedelta(days=7), Grade.GOOD, None)]}
    current = {"a": LEARNT, "b": None}
    before = counts_at(current, set(), history, START + timedelta(days=1), RULES)
    after = counts_at(current, set(), history, START + timedelta(days=8), RULES)
    assert (before.new, before.known) == (2, 0)
    assert (after.new, after.known + after.fragile) == (1, 1)
