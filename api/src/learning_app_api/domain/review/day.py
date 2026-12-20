from datetime import UTC, date, datetime, timedelta


def review_day(moment: datetime, start_hour_utc: int) -> date:
    """The day a review counts for. It is the same for everyone and starts at a set UTC hour,
    so that a late evening session is not cut in two (D-136)."""
    if moment.tzinfo is None:
        raise ValueError("a moment without time zone cannot be placed in a day")
    return (moment.astimezone(UTC) - timedelta(hours=start_hour_utc)).date()
