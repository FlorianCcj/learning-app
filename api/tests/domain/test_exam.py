"""CA-12: the plan of an exam. A person who follows it sees every card before the date."""

from datetime import UTC, date, datetime, timedelta

import pytest

from learning_app_api.domain.review.exam import plan_exam
from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate

RULES = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.9)
NOW = datetime(2026, 12, 19, 12, tzinfo=UTC)
TODAY = NOW.date()


def plan(cards, exam_on: date, *, now=NOW, graded=None, learned=frozenset()):
    return plan_exam(
        cards,
        exam_on=exam_on,
        final_days=3,
        graded=graded or {},
        learned_today=learned,
        now=now,
        rules=RULES,
    )


def known(*, due_in: int, stability: float = 10, reviewed: int = 5) -> Progress:
    return Progress(stability, 5, TODAY - timedelta(days=reviewed), TODAY + timedelta(days=due_in))


def test_new_cards_are_shared_between_the_days_left() -> None:
    found = plan(dict.fromkeys(range(108)), date(2026, 12, 31))

    assert (found.new_per_day, found.known_per_day, len(found.today)) == (9, 0, 9)
    assert found.next_return == (1, 9)


def test_what_is_learned_today_counts_in_the_share_of_today() -> None:
    cards = dict.fromkeys(range(108)) | {card: known(due_in=2, reviewed=0) for card in range(3)}
    found = plan(
        cards, date(2026, 12, 31), learned={0, 1, 2}, graded=dict.fromkeys(range(3), TODAY)
    )

    assert found.new_today == 6


def test_a_missed_day_is_shared_between_the_next_ones() -> None:
    cards = dict.fromkeys(range(108))

    assert plan(cards, date(2026, 12, 31), now=NOW + timedelta(days=3)).new_per_day == 12


@pytest.mark.parametrize("days", [0, 1])
def test_everything_is_left_for_the_last_day(days: int) -> None:
    cards = {**dict.fromkeys(range(5)), "far": known(due_in=40)}

    assert len(plan(cards, TODAY + timedelta(days=days)).today) == 6


def test_a_known_card_comes_at_its_own_time_before_the_exam() -> None:
    found = plan({"a": known(due_in=0), "b": known(due_in=4)}, TODAY + timedelta(days=12))

    assert found.today == ["a"]
    assert found.next_return == (4, 1)


def test_a_card_due_after_the_exam_comes_once_in_the_last_days() -> None:
    cards = {
        name: known(due_in=60, stability=s) for name, s in (("weak", 12), ("ok", 40), ("sure", 90))
    }
    exam = TODAY + timedelta(days=12)

    assert plan(cards, exam).today == []
    assert plan(cards, exam).next_return == (9, 1)
    shown = []
    for days in (9, 10, 11):
        now = NOW + timedelta(days=days)
        today = plan(
            cards, exam, now=now, graded=dict.fromkeys(shown, now.date() - timedelta(days=1))
        ).today
        shown += today
    assert shown == ["sure", "ok", "weak"]


def test_a_card_seen_today_in_the_last_round_is_not_replaced_by_another() -> None:
    cards = {name: known(due_in=60) for name in "abc"}

    assert plan(cards, TODAY + timedelta(days=3), graded={"a": TODAY}).today == []


@pytest.mark.parametrize("left", [1, 2, 5, 12, 30])
@pytest.mark.parametrize("grades", [(Grade.GOOD,), (Grade.EASY,), (Grade.HARD, Grade.GOOD)])
def test_following_the_plan_shows_every_card_and_leaves_none_for_after(left: int, grades) -> None:
    exam = TODAY + timedelta(days=left)
    cards: dict[int, Progress | None] = dict.fromkeys(range(40))
    cards |= {card: known(due_in=card % 45, stability=card) for card in range(40, 80)}
    graded: dict[int, date] = {}
    for day in range(left):
        now = NOW + timedelta(days=day)
        learned: set[int] = set()
        while today := plan(cards, exam, now=now, graded=graded, learned=learned).today:
            card = today[0]
            if cards[card] is None:
                learned.add(card)
            cards[card] = rate(cards[card], grades[card % len(grades)], now=now, rules=RULES)
            graded[card] = now.date()

    end = NOW + timedelta(days=left - 1)
    assert plan(cards, exam, now=end, graded=graded).next_return is None
    assert all(progress and progress.due_on >= exam for progress in cards.values())
    assert min(graded.values()) >= exam - timedelta(days=3)
    assert len(graded) == 80
