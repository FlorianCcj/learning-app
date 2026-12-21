"""The time that decides whether a right is still valid. It never comes from the caller, so no
use case can be asked what was readable at another date."""

from datetime import UTC, datetime


def now() -> datetime:
    return datetime.now(UTC)
