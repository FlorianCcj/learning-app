"""Where a person was with their cards in the past, from the history of ratings (D-139).
Only states come out of it: new, fragile or known. Never a grade."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from learning_app_api.domain.review.schedule import Grade, Progress, Rules
from learning_app_api.domain.review.session import Counts, count

WEEK = timedelta(days=7)


@dataclass(frozen=True)
class Past:
    """One rating, as it changed the progress on one thing to review."""

    rated_at: datetime
    grade: Grade
    # The progress before it. None: it was new.
    before: Progress | None


def weeks(since: datetime, now: datetime, *, most: int) -> list[datetime]:
    """The end of each week since `since`, then now. The `most` last ones."""
    points = []
    point = since + WEEK
    while point < now:
        points.append(point)
        point += WEEK
    return [*points, now][-most:]


def state_at(
    current: Progress | None, failed_now: bool, history: Sequence[Past], at: datetime
) -> tuple[Progress | None, bool]:
    """The progress at that time, and whether its last grade was "again". `history`: the kept
    ratings, oldest first. A grade too old to be kept counts as not "again"."""
    later = [past for past in history if past.rated_at > at]
    if not later:
        return current, failed_now
    earlier = [past for past in history if past.rated_at <= at]
    return later[0].before, bool(earlier) and earlier[-1].grade == Grade.AGAIN


def counts_at[Key](
    current: Mapping[Key, Progress | None],
    failed_now: set[Key],
    history: Mapping[Key, Sequence[Past]],
    at: datetime,
    rules: Rules,
) -> Counts:
    """New, fragile and known at that time, for these things to review."""
    states = {
        key: state_at(progress, key in failed_now, history.get(key, ()), at)
        for key, progress in current.items()
    }
    return count(
        {key: progress for key, (progress, _) in states.items()},
        failed={key for key, (_, failed) in states.items() if failed},
        now=at,
        rules=rules,
    )
