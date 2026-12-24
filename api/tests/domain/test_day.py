"""The day of a review starts at 2 h UTC for everyone (D-136)."""

from datetime import UTC, date, datetime, timedelta, timezone

import pytest

from learning_app_api.domain.review.day import review_day

PARIS_WINTER = timezone(timedelta(hours=1))


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (datetime(2026, 12, 20, 1, 59, tzinfo=UTC), date(2026, 12, 19)),
        (datetime(2026, 12, 20, 2, 0, tzinfo=UTC), date(2026, 12, 20)),
        (datetime(2026, 12, 20, 2, 59, tzinfo=PARIS_WINTER), date(2026, 12, 19)),
        (datetime(2026, 12, 20, 3, 0, tzinfo=PARIS_WINTER), date(2026, 12, 20)),
    ],
)
def test_a_late_evening_belongs_to_the_day_before(moment: datetime, expected: date) -> None:
    assert review_day(moment, start_hour_utc=2) == expected


def test_the_start_hour_is_a_setting() -> None:
    moment = datetime(2026, 12, 20, 1, 59, tzinfo=UTC)

    assert review_day(moment, start_hour_utc=0) == date(2026, 12, 20)


def test_refuses_a_moment_without_time_zone() -> None:
    with pytest.raises(ValueError, match="time zone"):
        review_day(datetime(2026, 12, 20, 12), start_hour_utc=2)  # noqa: DTZ001
