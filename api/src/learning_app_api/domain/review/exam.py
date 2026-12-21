"""A plan that brings every card back before an exam (D-58). It is worked out again each time and
never changes the progress: once the date has passed, the cards are back to their own rhythm."""

from collections import Counter
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from learning_app_api.domain.review.day import review_day
from learning_app_api.domain.review.schedule import Progress, Rules, is_due, recall


@dataclass(frozen=True)
class Plan[Key]:
    # What to review now: known cards, nearest to be forgotten first, then new ones.
    today: list[Key]
    new_today: int
    # On average, until the exam.
    new_per_day: int
    known_per_day: int
    # The next day that has cards: in how many days, and how many.
    next_return: tuple[int, int] | None


def days_left(exam_on: date, today: date) -> int:
    """0 on the day of the exam, negative once it has passed."""
    return (exam_on - today).days


def last_round_starts(exam_on: date, final_days: int) -> date:
    return exam_on - timedelta(days=final_days)


def plan_exam[Key](
    cards: Mapping[Key, Progress | None],
    *,
    exam_on: date,
    final_days: int,
    graded: Mapping[Key, date],
    learned_today: Collection[Key],
    now: datetime,
    rules: Rules,
) -> Plan[Key]:
    """`graded`: the last day each card was graded, for those graded since the last round
    started, or today."""
    today = review_day(now, rules.day_start_hour_utc)
    # The day of the exam itself only serves when nothing else is left.
    days = max(1, days_left(exam_on, today))
    round_starts = last_round_starts(exam_on, final_days)
    load: Counter[int] = Counter()

    due, last_round = [], {}
    for key, progress in cards.items():
        if progress is None:
            continue
        if is_due(progress, now=now, rules=rules):
            due.append(key)
        elif progress.due_on < exam_on:
            load[(progress.due_on - today).days] += 1
        elif key not in graded or graded[key] < round_starts:
            last_round[key] = progress

    at_exam = datetime.combine(exam_on, time(12), tzinfo=UTC)
    surest_first = sorted(
        last_round, key=lambda key: recall(last_round[key], now=at_exam, rules=rules), reverse=True
    )
    skipped = max(0, days_left(round_starts, today))
    already = sum(
        graded.get(key) == today and progress is not None and progress.reviewed_on < today
        for key, progress in cards.items()
    )
    rounds = _spread(len(last_round), days - skipped, already if not skipped else 0)

    new = [key for key, progress in cards.items() if progress is None]
    lessons = _spread(len(new), days, len(learned_today & cards.keys()))

    known_now = [*due, *(surest_first[: rounds[0]] if not skipped else [])]
    load.update({skipped + day: count for day, count in enumerate(rounds)})
    load.update(dict(enumerate(lessons)))
    known = (
        len(due)
        + len(last_round)
        + sum(
            progress is not None and key not in last_round and today < progress.due_on < exam_on
            for key, progress in cards.items()
        )
    )
    after_today = [(day, count) for day, count in load.items() if day > 0 and count]
    return Plan(
        today=[
            *sorted(known_now, key=lambda key: recall(_started(cards, key), now=now, rules=rules)),
            *new[: lessons[0]],
        ],
        new_today=lessons[0],
        new_per_day=_ceil(len(new), days),
        known_per_day=_ceil(known, days),
        next_return=min(after_today) if after_today else None,
    )


def _spread(count: int, days: int, done: int) -> list[int]:
    """Equal shares. What was already done today counts in the share of today."""
    total = count + done
    ends = [max(done, _ceil(total * (day + 1), days)) for day in range(days)]
    return [end - start for start, end in zip([done, *ends], ends, strict=False)]


def _ceil(amount: int, parts: int) -> int:
    return -(-amount // parts)


def _started[Key](cards: Mapping[Key, Progress | None], key: Key) -> Progress:
    progress = cards[key]
    if progress is None:
        raise ValueError("a new card has no progress")
    return progress
