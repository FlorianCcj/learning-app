"""Which cards to review now, and when the next ones come back."""

from collections import Counter
from collections.abc import Iterable, Mapping
from datetime import datetime

from learning_app_api.domain.review.day import review_day
from learning_app_api.domain.review.schedule import Progress, Rules, is_due


def to_review[Key](
    cards: Mapping[Key, Progress | None], *, now: datetime, rules: Rules
) -> list[Key]:
    """Due cards, the latest ones first, then new cards in the order they were given. When only
    failed cards are still waiting, they come back at once (TAD, section 5)."""
    started = [(key, progress) for key, progress in cards.items() if progress]
    due = [(key, progress) for key, progress in started if is_due(progress, now=now, rules=rules)]
    due.sort(key=lambda found: found[1].due_on)
    offered = [key for key, _ in due] + [key for key, progress in cards.items() if not progress]
    if offered:
        return offered
    waiting = [(progress.again_at, key) for key, progress in started if progress.again_at]
    return [key for _, key in sorted(waiting, key=lambda found: found[0])]


def next_return(
    progress: Iterable[Progress], *, now: datetime, rules: Rules
) -> tuple[int, int] | None:
    """In how many days the next cards come back, and how many of them (D-59)."""
    today = review_day(now, rules.day_start_hour_utc)
    days = Counter((found.due_on - today).days for found in progress if found.due_on > today)
    return min(days.items()) if days else None
