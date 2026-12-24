"""Two people who use the app without an account, each with a first deck; two who have one."""

from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID

import pytest

from learning_app_api.domain.accounts import Identity
from learning_app_api.services import clock
from learning_app_api.services.accounts import create_account
from learning_app_api.services.context import Context
from learning_app_api.services.decks import create_deck
from learning_app_api.services.sessions import identify
from learning_app_api.store import administrators

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


@pytest.fixture(autouse=True)
def set_clock(monkeypatch: pytest.MonkeyPatch) -> Callable[[datetime], None]:
    """Rights are judged at this time."""

    def set_to(now: datetime) -> None:
        monkeypatch.setattr(clock, "now", lambda: now)

    set_to(NOW)
    return set_to


@pytest.fixture
def alice(context: Context) -> UUID:
    return account(context, "alice_d")


@pytest.fixture
def sam(context: Context) -> UUID:
    return account(context, "sam_k")


def account(context: Context, pseudonym: str) -> UUID:
    """Their address is `<pseudonym>@example.com`."""
    token = create_account(
        context,
        Identity(f"google-{pseudonym}", f"{pseudonym}@example.com"),
        visitor=None,
        age_declared=True,
        pseudonym=pseudonym,
        first_name="",
        last_name="",
        now=NOW,
    ).token
    found = identify(context, token, now=NOW)
    assert found
    return found


def administrator(context: Context, pseudonym: str) -> UUID:
    """An account with the role, without an install code: as many as a test needs."""
    person = account(context, pseudonym)
    with context.database.write() as session:
        administrators.add(session, person)
    return person


@pytest.fixture
def lea(context: Context) -> UUID:
    return person(context)


@pytest.fixture
def hugo(context: Context) -> UUID:
    return person(context)


def person(context: Context) -> UUID:
    token = create_deck(context, None, "Premier deck", now=NOW).new_session
    found = identify(context, token, now=NOW)
    assert found
    return found
