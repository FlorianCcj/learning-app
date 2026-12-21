"""Using the app without an account (D-45)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from learning_app_api.services.context import AccountRequired, Context
from learning_app_api.services.decks import create_deck
from learning_app_api.services.sessions import identify

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)
SESSION_DAYS = 30


def open_session(context: Context, now: datetime = NOW) -> str:
    token = create_deck(context, None, "Biologie", now=now).new_session
    assert token
    return token


def test_a_session_is_recognized(context: Context) -> None:
    assert identify(context, open_session(context), now=NOW) is not None


def test_two_sessions_are_two_people(context: Context) -> None:
    first, second = open_session(context), open_session(context)

    assert identify(context, first, now=NOW) != identify(context, second, now=NOW)


@pytest.mark.parametrize("token", [None, "", "unknown", "é"])
def test_an_unknown_session_is_nobody(context: Context, token: str | None) -> None:
    open_session(context)

    assert identify(context, token, now=NOW) is None


def test_a_session_without_visit_ends(context: Context) -> None:
    token = open_session(context)

    assert identify(context, token, now=NOW + timedelta(days=SESSION_DAYS, seconds=1)) is None


def test_each_visit_prolongs_the_session(context: Context) -> None:
    token = open_session(context)
    visit = NOW + timedelta(days=SESSION_DAYS - 1)
    person = identify(context, token, now=visit)

    assert person is not None
    assert identify(context, token, now=visit + timedelta(days=SESSION_DAYS - 1)) == person


def test_the_database_does_not_hold_what_opens_a_session(context: Context) -> None:
    token = open_session(context)

    with context.database.read() as session:
        stored = session.execute(text("SELECT * FROM sessions")).all()
    assert len(stored) == 1
    assert token not in str(stored)


def test_without_anonymous_use_an_account_is_needed(make_settings, database_url: str) -> None:
    closed = Context.open(make_settings(database_url=database_url, anonymous_enabled=False))

    with pytest.raises(AccountRequired):
        create_deck(closed, None, "Biologie", now=NOW)


def test_turning_anonymous_use_off_closes_the_open_sessions(
    context: Context, make_settings, database_url: str
) -> None:
    token = open_session(context)
    closed = Context.open(make_settings(database_url=database_url, anonymous_enabled=False))

    assert identify(closed, token, now=NOW) is None
