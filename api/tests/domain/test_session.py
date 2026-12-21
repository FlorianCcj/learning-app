"""Which cards a session offers, and in what order."""

from datetime import UTC, datetime, timedelta

from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate
from learning_app_api.domain.review.session import next_return, to_review

RULES = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.9)
NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


def graded(grade: Grade, *, days_ago: int = 0, minutes_ago: int = 0) -> Progress:
    return rate(None, grade, now=NOW - timedelta(days=days_ago, minutes=minutes_ago), rules=RULES)


def test_due_cards_come_first_the_oldest_first_then_the_new_ones() -> None:
    cards = {
        "new 1": None,
        "due": graded(Grade.GOOD, days_ago=2),
        "late": graded(Grade.GOOD, days_ago=9),
        "new 2": None,
        "not due": graded(Grade.EASY),
    }

    assert to_review(cards, now=NOW, rules=RULES) == ["late", "due", "new 1", "new 2"]


def test_a_failed_card_waits_while_others_remain() -> None:
    cards = {"failed": graded(Grade.AGAIN, minutes_ago=3), "new": None}

    assert to_review(cards, now=NOW, rules=RULES) == ["new"]


def test_failed_cards_come_back_at_once_when_nothing_else_remains() -> None:
    cards = {
        "second": graded(Grade.AGAIN, minutes_ago=1),
        "first": graded(Grade.AGAIN, minutes_ago=3),
        "done": graded(Grade.GOOD),
    }

    assert to_review(cards, now=NOW, rules=RULES) == ["first", "second"]


def test_says_when_the_next_cards_come_back_and_how_many() -> None:
    cards = [graded(Grade.GOOD), graded(Grade.GOOD), graded(Grade.EASY)]

    assert next_return(cards, now=NOW, rules=RULES) == (2, 2)


def test_without_any_graded_card_nothing_comes_back() -> None:
    assert next_return([], now=NOW, rules=RULES) is None


def test_a_card_that_is_still_due_is_not_a_return() -> None:
    assert next_return([graded(Grade.GOOD, days_ago=9)], now=NOW, rules=RULES) is None
