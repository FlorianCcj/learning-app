from datetime import UTC, datetime, timedelta

# Taken before the clock of the other tests is set.
from learning_app_api.services.clock import now as real_now


def test_the_time_is_utc_and_now() -> None:
    found = real_now()
    assert found.tzinfo is UTC
    assert abs(datetime.now(UTC) - found) < timedelta(seconds=5)
