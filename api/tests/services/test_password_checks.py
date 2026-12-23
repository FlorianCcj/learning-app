"""s47: what the acceptance tests of `test_change_password.py`, which are frozen, do not cover."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_change_password import CHANGED, NEW, change
from tests.services.test_passwords import (
    PASSWORD,
    SIGNED_IN,
    WRONG,
    enter,
    join,
    outcome,
    person_of,
)
from tests.whole_database import read_all

from learning_app_api.services import accounts
from learning_app_api.services.accounts import read_profile
from learning_app_api.services.context import Context, Refused, TooManyRequests
from learning_app_api.services.sessions import identify

REFUSED = (Refused, "current_password_wrong", None)


def test_an_attempt_counts_even_when_the_check_fails_halfway(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    nina = person_of(context, join(context))

    def crash(*_: object) -> bool:
        raise MemoryError

    monkeypatch.setattr(accounts, "matches", crash)
    for _ in range(5):
        with pytest.raises(MemoryError):
            change(context, nina)
    assert outcome(change, context, nina) == (TooManyRequests, "current_password_blocked", 15)


def test_a_password_replaced_during_the_check_refuses_the_second_change(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    nina = person_of(context, join(context))
    check, first = accounts.matches, []

    def check_slowly(typed: str, fingerprint: str | None) -> bool:
        """The other change starts and ends meanwhile."""
        right = check(typed, fingerprint)
        if not first:
            first.append(None)
            first.append(change(context, nina, new=NEW))
        return right

    monkeypatch.setattr(accounts, "matches", check_slowly)
    assert outcome(change, context, nina, new="une-autre-phrase-encore") == REFUSED
    # Nothing of the second one is left: neither its password, nor the end of the new session.
    assert identify(context, first[1], now=NOW) == nina
    assert outcome(enter, context, "nina_bio", NEW) == SIGNED_IN


def test_the_right_password_forgets_the_mistakes_but_not_those_of_the_sign_in(
    context: Context,
) -> None:
    nina = person_of(context, join(context))
    for _ in range(5):
        outcome(enter, context, "nina_bio", WRONG)
    blocked = (TooManyRequests, "sign_in_blocked", 15)
    assert outcome(enter, context, "nina_bio") == blocked

    for current, new in ((PASSWORD, NEW), (NEW, PASSWORD)):
        for _ in range(4):
            assert outcome(change, context, nina, WRONG) == REFUSED
        assert outcome(change, context, nina, current, new) == CHANGED
    # The one who tried from outside still waits.
    assert outcome(enter, context, "nina_bio") == blocked


def test_an_account_from_google_has_no_password_to_change(context: Context, alice: UUID) -> None:
    before = read_all(context.database)

    # Not even an attempt is counted.
    assert outcome(change, context, alice) == (Refused, "account_without_password", None)
    assert read_all(context.database) == before
    assert read_profile(context, alice, now=NOW).has_password is False
    nina = person_of(context, join(context))
    assert read_profile(context, nina, now=NOW).has_password is True
