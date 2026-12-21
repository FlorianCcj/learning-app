"""D-134: whoever asks too much is refused for a while."""

from datetime import timedelta

import pytest
from tests.services.conftest import NOW

from learning_app_api.services.context import Context, TooManyRequests
from learning_app_api.services.limits import count_request, forget_requests

# Session cookies, as a browser sends them.
SESSION, OTHER, THIRD = "session-1", "session-2", "session-3"


def test_a_session_that_asks_too_much_waits_a_minute(make_settings, database_url) -> None:
    context = Context.open(make_settings(database_url=database_url, rate_limit_session=2))
    for _ in range(2):
        count_request(context, token=SESSION, address=None, now=NOW)
    with pytest.raises(TooManyRequests):
        count_request(context, token=SESSION, address=None, now=NOW)
    count_request(context, token=OTHER, address=None, now=NOW)
    count_request(context, token=SESSION, address=None, now=NOW + timedelta(minutes=1))
    assert forget_requests(context, NOW + timedelta(days=2)) > 0


def test_all_the_sessions_of_an_address_count_together(make_settings, database_url) -> None:
    context = Context.open(
        make_settings(database_url=database_url, rate_limit_session=10, rate_limit_address=2)
    )
    count_request(context, token=SESSION, address="192.0.2.1", now=NOW)
    count_request(context, token=OTHER, address="192.0.2.1", now=NOW)
    with pytest.raises(TooManyRequests):
        count_request(context, token=THIRD, address="192.0.2.1", now=NOW)
