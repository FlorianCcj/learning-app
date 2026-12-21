"""Two people who use the app without an account, each with a first deck."""

from datetime import UTC, datetime
from uuid import UUID

import pytest

from learning_app_api.services.context import Context
from learning_app_api.services.decks import create_deck
from learning_app_api.services.sessions import identify

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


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
