"""Which cards a session offers, and in what order (D-58, D-93, D-102)."""

from datetime import UTC, datetime, timedelta

from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate
from learning_app_api.domain.review.session import Counts, Mode, count, next_return, select

RULES = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.9, fragile_below=0.7)
NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


def graded(grade: Grade, *, days_ago: int = 0, minutes_ago: int = 0) -> Progress:
    return rate(None, grade, now=NOW - timedelta(days=days_ago, minutes=minutes_ago), rules=RULES)


def offered(cards, mode: Mode, *, failed=(), size=None) -> list[str]:
    return select(cards, mode, failed=failed, size=size, now=NOW, rules=RULES)


CARDS = {
    "new 1": None,
    "due": graded(Grade.GOOD, days_ago=2),
    "forgotten": graded(Grade.GOOD, days_ago=40),
    "new 2": None,
    "known": graded(Grade.EASY),
    "failed": graded(Grade.AGAIN, minutes_ago=3),
}


def test_the_review_of_the_day_is_made_of_due_cards_the_nearest_to_be_forgotten_first() -> None:
    """CA-64."""
    assert offered(CARDS, Mode.DUE, failed={"failed"}) == ["forgotten", "due"]
    assert offered(CARDS, Mode.DUE, failed={"failed"}, size=1) == ["forgotten"]


def test_the_nearest_to_be_forgotten_is_not_always_the_latest() -> None:
    strong = graded(Grade.EASY, days_ago=12)  # due 4 days ago
    weak = graded(Grade.HARD, days_ago=4)  # due 3 days ago

    assert strong.due_on < weak.due_on
    assert offered({"strong": strong, "weak": weak}, Mode.DUE) == ["weak", "strong"]


def test_failed_cards_come_back_at_once_when_nothing_else_is_due() -> None:
    cards = {
        "second": graded(Grade.AGAIN, minutes_ago=1),
        "first": graded(Grade.AGAIN, minutes_ago=3),
        "done": graded(Grade.GOOD),
        "new": None,
    }

    assert offered(cards, Mode.DUE, failed={"first", "second"}) == ["first", "second"]


def test_learning_takes_new_cards_then_fragile_ones() -> None:
    """CA-10."""
    assert offered(CARDS, Mode.LEARN, failed={"failed"}) == [
        "new 1",
        "new 2",
        "forgotten",
        "failed",
    ]
    assert offered(CARDS, Mode.LEARN, failed={"failed"}, size=3) == ["new 1", "new 2", "forgotten"]


def test_cramming_takes_every_card_due_or_not() -> None:
    """CA-11."""
    assert offered(CARDS, Mode.CRAM, failed={"failed"}) == list(CARDS)


def test_a_card_is_new_fragile_or_known() -> None:
    """CA-72."""
    assert count(CARDS, failed={"failed"}, now=NOW, rules=RULES) == Counts(
        due=2, new=2, fragile=2, known=2
    )


def test_a_card_becomes_fragile_when_it_is_probably_forgotten() -> None:
    """The example of the TAD: graded "good" once, fragile after 22 days."""
    for days, fragile in [(21, 0), (22, 1)]:
        cards = {"card": graded(Grade.GOOD, days_ago=days)}
        assert count(cards, failed=(), now=NOW, rules=RULES).fragile == fragile


def test_says_when_the_next_cards_come_back_and_how_many() -> None:
    cards = [graded(Grade.GOOD), graded(Grade.GOOD), graded(Grade.EASY)]

    assert next_return(cards, now=NOW, rules=RULES) == (2, 2)


def test_without_any_graded_card_nothing_comes_back() -> None:
    assert next_return([], now=NOW, rules=RULES) is None


def test_a_card_that_is_still_due_is_not_a_return() -> None:
    assert next_return([graded(Grade.GOOD, days_ago=9)], now=NOW, rules=RULES) is None
