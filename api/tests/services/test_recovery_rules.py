"""s48: what the acceptance tests of `test_recovery_codes.py`, which are frozen, do not cover."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from threading import Barrier, BrokenBarrierError
from uuid import UUID

import pytest
from sqlalchemy import event, text
from tests.services.test_change_password import NEW, OMAR, change
from tests.services.test_passwords import (
    SIGNED_IN,
    WRONG,
    enter,
    join,
    outcome,
    person_of,
    studied_deck,
)
from tests.services.test_recovery_codes import (
    CODE_WRONG,
    LATEST,
    recover,
    renew,
    see,
    take_codes_away,
)
from tests.whole_database import read_all

from learning_app_api.services import accounts
from learning_app_api.services.context import Context, Refused, TooManyRequests
from learning_app_api.services.decks import list_decks
from learning_app_api.services.recovery_codes import RecoveryCodes

# Well formed, and nobody's.
UNKNOWN_CODE = "ABCD-EFGH-JKMN-PQRS"
PASSWORD_WRONG = (Refused, "current_password_wrong", None)


def test_a_code_sent_twice_at_once_opens_the_account_once(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = join(context)
    nina = person_of(context, first)
    compute, check = accounts.hash_password, accounts.opens
    computed, checked = Barrier(2), Barrier(2)

    def compute_together(password: str) -> str:
        """Both have done their slow work when the transactions start: a check made before it would
        let both in."""
        fingerprint = compute(password)
        computed.wait(timeout=10)
        return fingerprint

    def check_slowly(*asked: object) -> bool:
        """The one that is let in waits for the other, in vain: outside the transaction that
        writes, both would be checked before the codes are replaced."""
        right = check(*asked)
        with suppress(BrokenBarrierError):
            checked.wait(timeout=0.5)
        return right

    monkeypatch.setattr(accounts, "hash_password", compute_together)
    monkeypatch.setattr(accounts, "opens", check_slowly)
    with ThreadPoolExecutor(2) as pool:
        told = list(
            pool.map(
                lambda new: outcome(recover, context, "nina_bio", first.recovery_codes[0], new),
                (NEW, LATEST),
            )
        )

    assert sorted(told, key=str) == sorted([SIGNED_IN, CODE_WRONG], key=str)
    owners = [row["user_id"] for row in read_all(context.database)["sessions"]]
    assert owners == [nina.hex]


def test_a_new_password_too_short_does_not_cost_the_code(context: Context) -> None:
    code = join(context).recovery_codes[0]
    before = read_all(context.database)

    for identifier in ("nina_bio", "personne"):
        told = outcome(recover, context, identifier, code, "court")
        assert told == (Refused, "password_too_short", 16), identifier
    assert read_all(context.database) == before
    assert outcome(recover, context, "nina_bio", code) == SIGNED_IN


def test_the_codes_of_an_account_open_no_other_one(context: Context) -> None:
    """Whoever can write in the database cannot give their own codes to someone else (D-165)."""
    first, other = join(context), join(context, **OMAR)
    nina, omar = person_of(context, first), person_of(context, other)
    with context.database.write() as session:
        copied = session.execute(
            text(
                "UPDATE recovery_codes SET sealed ="
                " (SELECT sealed FROM recovery_codes WHERE user_id = :omar) WHERE user_id = :nina"
            ),
            {"omar": omar.hex, "nina": nina.hex},
        )
        assert copied.rowcount == 1

    for code in (other.recovery_codes[0], first.recovery_codes[0]):
        assert outcome(recover, context, "nina_bio", code) == CODE_WRONG
    assert see(context, nina) == RecoveryCodes("unreadable", ())
    # The same row, where it belongs.
    assert see(context, omar) == RecoveryCodes("ready", other.recovery_codes)
    assert outcome(recover, context, "omar", other.recovery_codes[0]) == SIGNED_IN


def test_every_refusal_asks_the_database_as_much(context: Context, alice: UUID) -> None:
    """The duration would tell which accounts exist (D-159)."""
    code = join(context).recovery_codes[0]
    of_omar = join(context, **OMAR).recovery_codes[0]
    take_codes_away(context.database, "omar")
    asked: list[str] = []

    @event.listens_for(context.database.engine, "before_cursor_execute")
    def record(_connection, _cursor, statement: str, *_: object) -> None:
        asked.append(statement)

    counts = {}
    for case, identifier, typed in (
        ("nobody", "personne", code),
        ("no password", "alice_d", code),
        ("no codes", "omar", of_omar),
        ("wrong code", "nina_bio", UNKNOWN_CODE),
        ("not a code", "nina_bio", "é" * 16),
    ):
        asked.clear()
        assert outcome(recover, context, identifier, typed) == CODE_WRONG, case
        counts[case] = len(asked)
    assert counts["nobody"] > 0
    assert counts == dict.fromkeys(counts, counts["nobody"])


def test_a_code_forgets_the_passwords_typed_again(context: Context) -> None:
    """Whoever was typing them had a session of the account: it is over."""
    first = join(context)
    nina = person_of(context, first)
    for _ in range(5):
        assert outcome(see, context, nina, WRONG)[1] == "current_password_wrong"
    assert outcome(see, context, nina) == (TooManyRequests, "current_password_blocked", 15)

    second = recover(context, "nina_bio", first.recovery_codes[0])
    assert see(context, nina, NEW) == RecoveryCodes("ready", second.recovery_codes)


@pytest.mark.parametrize("ask", [see, renew])
def test_a_password_replaced_during_the_check_gives_no_codes(
    context: Context, monkeypatch: pytest.MonkeyPatch, ask: Callable[..., RecoveryCodes]
) -> None:
    """The former password is not enough for the codes that open the account."""
    nina = person_of(context, join(context))
    check, meanwhile = accounts.matches, []

    def check_slowly(typed: str, fingerprint: str | None) -> bool:
        """The change of password starts and ends meanwhile."""
        right = check(typed, fingerprint)
        if not meanwhile:
            meanwhile.append(None)
            change(context, nina)
            meanwhile.append(read_all(context.database))
        return right

    monkeypatch.setattr(accounts, "matches", check_slowly)
    assert outcome(ask, context, nina) == PASSWORD_WRONG
    # The codes given by the change are still the ones.
    assert read_all(context.database) == meanwhile[1]


def test_new_codes_forget_the_passwords_typed_wrong(context: Context) -> None:
    nina = person_of(context, join(context))

    for _ in range(2):
        # One less than what blocks.
        assert [outcome(renew, context, nina, WRONG) for _ in range(4)] == [PASSWORD_WRONG] * 4
        assert renew(context, nina).state == "ready"


def test_the_codes_do_not_show_when_what_carries_them_is_printed(context: Context) -> None:
    """An object can end up in the logs."""
    signed_in = join(context)
    seen = see(context, person_of(context, signed_in))

    assert len(seen.codes) == 8
    assert signed_in.recovery_codes == seen.codes
    for carrier in (signed_in, seen):
        printed = repr(carrier)
        assert [code for code in seen.codes if code in printed] == [], type(carrier)


def test_the_decks_made_without_an_account_follow_whoever_enters_with_a_code(
    context: Context, lea: UUID
) -> None:
    first = join(context)
    nina = person_of(context, first)
    deck = studied_deck(context, lea)
    # A refusal takes nothing from them.
    assert outcome(recover, context, "nina_bio", UNKNOWN_CODE, visitor=lea) == CODE_WRONG
    assert deck in {one.id for one in list_decks(context, lea)}

    entered = recover(context, "nina_bio", first.recovery_codes[0], visitor=lea)
    assert (person_of(context, entered), entered.added_decks) == (nina, 2)
    assert deck in {one.id for one in list_decks(context, nina)}


def test_an_account_from_google_has_no_recovery_codes(context: Context, alice: UUID) -> None:
    before = read_all(context.database)

    for ask in (see, renew):
        assert outcome(ask, context, alice) == (Refused, "account_without_password", None)
    # Not even an attempt is counted, and no code is given.
    assert read_all(context.database) == before
    assert outcome(enter, context, "alice_d")[1] == "sign_in_wrong"
