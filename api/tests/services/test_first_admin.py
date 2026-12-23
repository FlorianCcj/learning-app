"""s49: the role that the install code gives, with the database (D-161, D-166, D-80)."""

from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timedelta
from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_change_password import OMAR
from tests.services.test_passwords import SIGNED_IN, join, outcome, person_of
from tests.whole_database import places_of, read_all

from learning_app_api.services.account_deletion import delete_account, erase_accounts, preview
from learning_app_api.services.accounts import change_profile, read_profile
from learning_app_api.services.administrators import become_admin
from learning_app_api.services.context import Context, Forbidden, Refused
from learning_app_api.services.deadlines import process_deadlines
from learning_app_api.services.reports import list_reports

# Made up for these tests.
FIRST = "a-first-install-code-for-the-tests"
SECOND = "a-second-install-code-for-the-tests"
SAM = {"pseudonym": "sam_k", "email": "sam@example.com"}
CODE_WRONG = (Refused, "install_code_wrong", None)
# What `outcome` says when nothing is refused.
ACCEPTED = SIGNED_IN
# What the profile says, then what the moderation answers.
ADMIN = (True, ACCEPTED)
NOT_ADMIN = (False, (Forbidden, "right_too_low", None))


@pytest.fixture
def configured(context: Context, make_settings, database_url: str) -> Callable[[str], Context]:
    """The same instance, once the install code of its configuration has changed."""

    def configured(code: str) -> Context:
        return replace(
            context, settings=make_settings(database_url=database_url, install_code=code)
        )

    return configured


def become(context: Context, person: UUID, code: str, *, now: datetime = NOW) -> None:
    pseudonym = read_profile(context, person, now=now).pseudonym
    become_admin(context, person, pseudonym=pseudonym, code=code, now=now)


def role(context: Context, person: UUID, *, now: datetime = NOW) -> tuple[bool, object]:
    profile = read_profile(context, person, now=now)
    return profile.admin, outcome(list_reports, context, person, open_only=True)


def holders(context: Context) -> list[object]:
    """Who the database gives the role to."""
    rows = read_all(context.database).get("administrators", ())
    return sorted(row["user_id"] for row in rows)


def test_ac2_a_used_code_never_works_again(configured) -> None:
    app = configured(FIRST)
    nina = person_of(app, join(app))
    given = outcome(become, app, nina, FIRST), role(app, nina)
    erased_at = delete_account(app, nina, {}, now=NOW)
    # The daily run: the account goes, and so do the old counts of attempts.
    assert process_deadlines(app, now=erased_at)["accounts"] == 1

    # The same configuration, but for SESSION_SECRET: nothing kept may depend on it.
    restarted = replace(app, secret=b"another secret, for the same database")
    omar = person_of(restarted, join(restarted, now=erased_at, **OMAR), now=erased_at)
    assert outcome(become, restarted, omar, FIRST, now=erased_at) == CODE_WRONG
    assert role(restarted, omar, now=erased_at) == NOT_ADMIN
    assert holders(restarted) == []
    # It was the right code, and it did name someone.
    assert given == (ACCEPTED, ADMIN)


def test_ac6_the_role_stays_with_the_account_not_the_pseudonym(configured) -> None:
    app = configured(FIRST)
    nina = person_of(app, join(app))
    become(app, nina, FIRST)
    change_profile(app, nina, pseudonym="nina_chimie", first_name="", last_name="")
    other = person_of(app, join(app, pseudonym="nina_bio", email="omar@example.com"))

    names = [read_profile(app, person, now=NOW).pseudonym for person in (nina, other)]
    assert names == ["nina_chimie", "nina_bio"]
    assert [role(app, person) for person in (nina, other)] == [ADMIN, NOT_ADMIN]


def test_ac8_an_erased_account_leaves_no_role(configured) -> None:
    first, second = configured(FIRST), configured(SECOND)
    nina, omar = person_of(first, join(first)), person_of(first, join(first, **OMAR))
    become(first, nina, FIRST)
    become(second, omar, SECOND)

    assert holders(second) == sorted([nina.hex, omar.hex])
    erased_at = delete_account(second, nina, {}, now=NOW)
    # Until then, the person can change their mind, and still has the role (D-80).
    just_before = erased_at - timedelta(seconds=1)
    assert erase_accounts(second, just_before) == 0
    assert holders(second) == sorted([nina.hex, omar.hex])
    assert erase_accounts(second, erased_at) == 1
    assert holders(second) == [omar.hex]
    assert role(second, omar, now=erased_at) == ADMIN
    # Nor does the used code say whose it was (D-166).
    for written in (nina.hex, str(nina)):
        assert places_of(second.database, written) <= {("users", "id")}


def test_ac9_a_new_code_names_another_administrator(configured) -> None:
    first, second = configured(FIRST), configured(SECOND)
    nina, omar = person_of(first, join(first)), person_of(first, join(first, **OMAR))
    sam = person_of(first, join(first, **SAM))
    become(first, nina, FIRST)

    assert outcome(become, second, omar, SECOND) == ACCEPTED
    assert [role(second, person) for person in (nina, omar, sam)] == [ADMIN, ADMIN, NOT_ADMIN]
    # The former value, put back in the configuration.
    assert outcome(become, first, sam, FIRST) == CODE_WRONG
    assert role(first, sam) == NOT_ADMIN


def test_ac10_the_last_administrator_is_warned_and_can_leave(configured) -> None:
    first, second = configured(FIRST), configured(SECOND)
    nina, omar = person_of(first, join(first)), person_of(first, join(first, **OMAR))

    def warned() -> tuple[bool, bool]:
        """Nina, then Omar."""
        nina_is, omar_is = (preview(first, one, now=NOW).last_admin for one in (nina, omar))
        return nina_is, omar_is

    # Two ordinary accounts, and no administrator at all: there is nothing to warn of.
    assert warned() == (False, False)
    become(first, nina, FIRST)
    assert warned() == (True, False)
    become(second, omar, SECOND)
    assert warned() == (False, False)
    # Omar is leaving: he can change his mind, but nobody can count on it.
    delete_account(first, omar, {}, now=NOW)
    assert preview(first, nina, now=NOW).last_admin is True

    # Warned, not held back.
    erased_at = delete_account(first, nina, {}, now=NOW)
    assert erase_accounts(first, erased_at) == 2
    assert holders(first) == []
