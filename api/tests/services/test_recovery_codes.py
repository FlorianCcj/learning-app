"""s48: opening one's account with a recovery code, with the database (D-160, D-165)."""

from dataclasses import replace
from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from tests.services.conftest import NOW
from tests.services.test_change_password import CHANGED, NEW, OMAR, after, change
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

from learning_app_api.services.account_deletion import delete_account, erase_accounts
from learning_app_api.services.accounts import (
    SignedIn,
    recover_account,
    renew_recovery_codes,
    see_recovery_codes,
)
from learning_app_api.services.context import Context, Refused, TooManyRequests
from learning_app_api.services.recovery_codes import RecoveryCodes
from learning_app_api.store.engine import Database

# Made up for these tests.
LATEST = "neige-douce-du-soir"
CODE_WRONG = (Refused, "recovery_wrong", None)


def recover(
    context: Context,
    identifier: str,
    code: str,
    new: str = NEW,
    *,
    visitor: UUID | None = None,
    now: datetime = NOW,
) -> SignedIn:
    return recover_account(
        context, identifier=identifier, code=code, new=new, visitor=visitor, now=now
    )


def see(
    context: Context, person: UUID | None, password: str = PASSWORD, *, now: datetime = NOW
) -> RecoveryCodes:
    return see_recovery_codes(context, person, password=password, now=now)


def renew(
    context: Context, person: UUID | None, password: str = PASSWORD, *, now: datetime = NOW
) -> RecoveryCodes:
    return renew_recovery_codes(context, person, password=password, now=now)


def take_codes_away(database: Database, pseudonym: str) -> None:
    """As for an account made before there were codes."""
    with database.write() as session:
        gone = session.execute(
            text(
                "DELETE FROM recovery_codes"
                " WHERE user_id = (SELECT id FROM users WHERE pseudonym = :pseudonym)"
            ),
            {"pseudonym": pseudonym},
        )
        assert gone.rowcount == 1


def test_ac6_new_codes_replace_the_old_ones_or_come_first(
    context: Context, make_settings, database_url: str
) -> None:
    first, other = join(context), join(context, **OMAR)
    nina, omar = person_of(context, first), person_of(context, other)
    # The same instance, once its setting has changed.
    three = replace(context, settings=make_settings(database_url=database_url, recovery_codes=3))

    of_nina = renew(three, nina)
    assert (of_nina.state, len(set(of_nina.codes))) == ("ready", 3)
    take_codes_away(context.database, "omar")
    assert see(context, omar) == RecoveryCodes("none", ())
    of_omar = renew(three, omar)
    assert (of_omar.state, len(set(of_omar.codes))) == ("ready", 3)
    # Each one has their own.
    assert (see(context, nina), see(context, omar)) == (of_nina, of_omar)

    for pseudonym, before, now in (
        ("nina_bio", first.recovery_codes, of_nina.codes),
        ("omar", other.recovery_codes, of_omar.codes),
    ):
        assert len(before) == 8
        told = [outcome(recover, context, pseudonym, code) for code in before]
        assert told == [CODE_WRONG] * 8, pseudonym
        assert outcome(recover, context, pseudonym, now[-1]) == SIGNED_IN


def test_ac7_an_erased_account_leaves_no_code(context: Context) -> None:
    nina = person_of(context, join(context))
    other = join(context, **OMAR)
    omar = person_of(context, other)

    def holders() -> list[object]:
        return sorted(
            row["user_id"] for row in read_all(context.database).get("recovery_codes", ())
        )

    assert holders() == sorted([nina.hex, omar.hex])
    erased_at = delete_account(context, nina, {}, now=NOW)
    # Until then, the person can change their mind, and still has their codes (D-80).
    assert holders() == sorted([nina.hex, omar.hex])
    assert erase_accounts(context, erased_at) == 1
    assert holders() == [omar.hex]
    assert see(context, omar, now=erased_at) == RecoveryCodes("ready", other.recovery_codes)


def test_ac8_a_change_of_password_replaces_the_codes(context: Context) -> None:
    first = join(context)
    nina = person_of(context, first)

    assert outcome(change, context, nina) == CHANGED
    given = see(context, nina, NEW)
    assert (given.state, len(set(given.codes))) == ("ready", 8)
    assert len(first.recovery_codes) == 8
    told = [outcome(recover, context, "nina_bio", code, LATEST) for code in first.recovery_codes]
    assert told == [CODE_WRONG] * 8
    assert outcome(recover, context, "nina_bio", given.codes[1], LATEST) == SIGNED_IN
    assert outcome(enter, context, "nina_bio", LATEST) == SIGNED_IN


def test_ac9_a_code_works_while_the_sign_in_is_blocked(context: Context) -> None:
    first = join(context)
    nina = person_of(context, first)
    blocked = (TooManyRequests, "sign_in_blocked", 15)
    # Someone else tries both ways in.
    for identifier in ("nina_bio", "nina@example.com"):
        for _ in range(5):
            assert outcome(enter, context, identifier, WRONG)[1] == "sign_in_wrong"
        assert outcome(enter, context, identifier) == blocked

    assert len(first.recovery_codes) == 8
    second = recover(context, "nina_bio", first.recovery_codes[2])
    third = recover(context, "nina@example.com", second.recovery_codes[3], LATEST)
    assert person_of(context, third) == nina
    # The one who tried still waits, and so does the new password. Then it did change.
    for identifier in ("nina_bio", "nina@example.com"):
        assert outcome(enter, context, identifier, LATEST) == blocked
        assert outcome(enter, context, identifier, LATEST, now=after(15)) == SIGNED_IN


def test_ac10_unreadable_codes_are_told_and_can_be_replaced(context: Context) -> None:
    first = join(context)
    nina = person_of(context, first)
    # The same database, after SESSION_SECRET has changed.
    changed = replace(context, secret=b"another secret, for the same database")

    # Once more than the wrong passwords allowed: the right one is never blocked.
    assert [see(changed, nina) for _ in range(6)] == [RecoveryCodes("unreadable", ())] * 6
    # It is the secret, and nothing else.
    assert see(context, nina) == RecoveryCodes("ready", first.recovery_codes)

    given = renew(changed, nina)
    assert (given.state, len(set(given.codes))) == ("ready", 8)
    assert see(changed, nina) == given
    assert outcome(recover, changed, "nina_bio", first.recovery_codes[0]) == CODE_WRONG
    assert outcome(recover, changed, "nina_bio", given.codes[0]) == SIGNED_IN
