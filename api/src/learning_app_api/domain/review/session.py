"""Which cards to review now, and when the next ones come back."""

from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from learning_app_api.domain.review.day import review_day
from learning_app_api.domain.review.schedule import Progress, Rules, is_due, recall


class Mode(StrEnum):
    """Three of the four modes of D-58. Exams come with their own feature."""

    DUE = "due"
    LEARN = "learn"
    CRAM = "cram"


@dataclass(frozen=True)
class Counts:
    """Each card is new, fragile or known (D-102); a started one can also be due."""

    due: int = 0
    new: int = 0
    fragile: int = 0
    known: int = 0
    suspended: int = 0


def select[Key](
    cards: Mapping[Key, Progress | None],
    mode: Mode,
    *,
    failed: Collection[Key],
    size: int | None,
    now: datetime,
    rules: Rules,
) -> list[Key]:
    """The cards of a session, no more than `size`. `failed`: last graded "again"."""
    started = {key: progress for key, progress in cards.items() if progress}
    # The nearest to be forgotten first (D-93).
    by_risk = sorted(started, key=lambda key: recall(started[key], now=now, rules=rules))
    match mode:
        case Mode.DUE:
            chosen = [key for key in by_risk if is_due(started[key], now=now, rules=rules)]
            # When only failed cards are waiting, they come back at once (TAD, section 5).
            chosen = chosen or _waiting(started)
        case Mode.LEARN:
            chosen = [key for key, progress in cards.items() if not progress]
            chosen += [
                key
                for key in by_risk
                if is_fragile(started[key], failed=key in failed, now=now, rules=rules)
            ]
        case Mode.CRAM:
            chosen = list(cards)
    return chosen[:size]


def is_fragile(progress: Progress, *, failed: bool, now: datetime, rules: Rules) -> bool:
    """Last graded "again", or probably forgotten (D-58)."""
    return failed or recall(progress, now=now, rules=rules) < rules.fragile_below


def count[Key](
    cards: Mapping[Key, Progress | None], *, failed: Collection[Key], now: datetime, rules: Rules
) -> Counts:
    started = {key: progress for key, progress in cards.items() if progress}
    fragile = sum(
        is_fragile(progress, failed=key in failed, now=now, rules=rules)
        for key, progress in started.items()
    )
    return Counts(
        due=sum(is_due(progress, now=now, rules=rules) for progress in started.values()),
        new=len(cards) - len(started),
        fragile=fragile,
        known=len(started) - fragile,
    )


def next_return(
    progress: Iterable[Progress], *, now: datetime, rules: Rules
) -> tuple[int, int] | None:
    """In how many days the next cards come back, and how many of them (D-59)."""
    today = review_day(now, rules.day_start_hour_utc)
    days = Counter((found.due_on - today).days for found in progress if found.due_on > today)
    return min(days.items()) if days else None


def _waiting[Key](started: Mapping[Key, Progress]) -> list[Key]:
    waiting = [(progress.again_at, key) for key, progress in started.items() if progress.again_at]
    return [key for _, key in sorted(waiting, key=lambda found: found[0])]
