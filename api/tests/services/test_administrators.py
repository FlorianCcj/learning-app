"""s49: what the acceptance tests of `test_first_admin.py`, which are frozen, do not cover."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from dataclasses import replace
from threading import Barrier, BrokenBarrierError

import pytest
from tests.services.conftest import NOW, administrator
from tests.services.test_change_password import OMAR
from tests.services.test_first_admin import ACCEPTED, CODE_WRONG, FIRST, SECOND, become, holders
from tests.services.test_passwords import join, outcome, person_of
from tests.whole_database import read_all

from learning_app_api.services import administrators
from learning_app_api.services.account_deletion import (
    cancel_deletion,
    delete_account,
    erase_accounts,
    preview,
)
from learning_app_api.services.administrators import become_admin
from learning_app_api.services.context import Conflict, Context, Forbidden
from learning_app_api.store import administrators as store

ALREADY_ADMIN = (Conflict, "already_admin", None)


@pytest.fixture
def with_code(context: Context, make_settings, database_url: str) -> Callable[[str], Context]:
    """The same instance and the same database connections, with this install code."""

    def with_code(code: str) -> Context:
        settings = make_settings(database_url=database_url, install_code=code)
        return replace(context, settings=settings)

    return with_code


def test_two_people_with_the_same_code_at_once_make_one_administrator(
    with_code, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = with_code(FIRST)
    people = [person_of(app, join(app)), person_of(app, join(app, **OMAR))]
    count, check = administrators.count_install_code, store.is_used
    counted, checked = Barrier(2), Barrier(2)

    def count_together(*asked: object, **options: object) -> None:
        """Both have passed what is read first when the transactions start."""
        count(*asked, **options)
        counted.wait(timeout=10)

    def check_slowly(*asked: object) -> bool:
        """The first one waits for the other, in vain: outside the transaction that writes, both
        would find a code that nobody has used."""
        used = check(*asked)
        with suppress(BrokenBarrierError):
            checked.wait(timeout=0.5)
        return used

    monkeypatch.setattr(administrators, "count_install_code", count_together)
    monkeypatch.setattr(store, "is_used", check_slowly)
    with ThreadPoolExecutor(2) as pool:
        told = list(pool.map(lambda person: outcome(become, app, person, FIRST), people))

    assert sorted(told, key=str) == sorted([ACCEPTED, CODE_WRONG], key=str)
    assert holders(app) == [people[told.index(ACCEPTED)].hex]


def test_a_deletion_asked_meanwhile_refuses_the_role_and_keeps_the_code(with_code) -> None:
    """The route refuses such an account before: this is for a request already on its way."""
    app = with_code(FIRST)
    nina = person_of(app, join(app))
    delete_account(app, nina, {}, now=NOW)

    assert outcome(become, app, nina, FIRST) == (Forbidden, "account_being_deleted", None)
    assert holders(app) == []
    cancel_deletion(app, nina)
    assert outcome(become, app, nina, FIRST) == ACCEPTED


def test_an_account_changed_in_another_tab_gets_nothing_and_costs_nothing(with_code) -> None:
    app = with_code(FIRST)
    nina = person_of(app, join(app))
    before = read_all(app.database)

    # The page still shows Omar, who has signed out.
    told = outcome(become_admin, app, nina, pseudonym="omar", code=FIRST, now=NOW)
    assert told == (Conflict, "account_changed", None)
    # Not even an attempt.
    assert read_all(app.database) == before
    assert outcome(become, app, nina, FIRST) == ACCEPTED


def test_an_administrator_does_not_spend_a_new_code(
    with_code, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, second = with_code(FIRST), with_code(SECOND)
    nina, omar = person_of(first, join(first)), person_of(first, join(first, **OMAR))
    become(first, nina, FIRST)
    before = read_all(second.database)

    assert outcome(become, second, nina, SECOND) == ALREADY_ADMIN
    assert read_all(second.database) == before

    # The same form sent twice: the role arrives between the first look and the transaction.
    # Without `become`, which reads the profile: that would be the first look.
    with monkeypatch.context() as patched:
        patched.setattr(store, "is_administrator", _once_false(store.is_administrator))
        told = outcome(become_admin, second, nina, pseudonym="nina_bio", code=SECOND, now=NOW)
        assert told == ALREADY_ADMIN
    assert outcome(become, second, omar, SECOND) == ACCEPTED


def _once_false(look: Callable[..., bool]) -> Callable[..., bool]:
    seen: list[object] = []

    def late(*asked: object) -> bool:
        seen.append(asked)
        return look(*asked) if len(seen) > 1 else False

    return late


def test_the_spaces_around_a_code_do_not_make_another_one(with_code) -> None:
    pasted, plain = with_code(f" {FIRST}\n"), with_code(FIRST)
    nina, omar = person_of(plain, join(plain)), person_of(plain, join(plain, **OMAR))

    assert outcome(become, pasted, nina, f"\t{FIRST} \r\n") == ACCEPTED
    for app, typed in ((plain, FIRST), (pasted, FIRST), (plain, f"{FIRST} ")):
        assert outcome(become, app, omar, typed) == CODE_WRONG
    assert len(read_all(plain.database)["used_install_codes"]) == 1


def test_a_row_left_by_the_previous_version_is_not_another_administrator(context: Context) -> None:
    """It ignores this table: the account that it erases keeps its row (D-145)."""
    nina, omar = administrator(context, "nina"), administrator(context, "omar")
    assert preview(context, nina, now=NOW).last_admin is False
    erase_accounts(context, delete_account(context, omar, {}, now=NOW))
    with context.database.write() as session:
        store.add(session, omar)

    assert holders(context) == sorted([nina.hex, omar.hex])
    assert preview(context, nina, now=NOW).last_admin is True
