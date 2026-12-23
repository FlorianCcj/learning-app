"""s47: changing one's password, with the database (D-159, D-160)."""

from datetime import datetime, timedelta
from uuid import UUID

from tests.services.conftest import NOW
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

from learning_app_api.services.accounts import change_password
from learning_app_api.services.context import Context, Refused, TooManyRequests

# Made up for these tests.
NEW = "nuages-gris-du-matin"
# What `outcome` says when nothing is refused.
CHANGED = SIGNED_IN
OMAR = {"pseudonym": "omar", "email": "omar@example.com"}
SIGN_IN_WRONG = (Refused, "sign_in_wrong", None)


def change(
    context: Context,
    person: UUID | None,
    current: str = PASSWORD,
    new: str = NEW,
    *,
    now: datetime = NOW,
) -> str:
    return change_password(context, person, current=current, new=new, now=now)


def after(minutes: int) -> datetime:
    return NOW + timedelta(minutes=minutes)


def test_ac1_the_new_password_opens_the_account_and_the_old_one_does_not(context: Context) -> None:
    nina = person_of(context, join(context))
    # The same password, on the account of someone else.
    omar = person_of(context, join(context, **OMAR))

    assert outcome(change, context, nina) == CHANGED
    assert outcome(enter, context, "nina_bio", NEW) == SIGNED_IN
    assert person_of(context, enter(context, "nina_bio", NEW)) == nina
    assert outcome(enter, context, "nina_bio", PASSWORD) == SIGN_IN_WRONG
    assert person_of(context, enter(context, "omar", PASSWORD)) == omar


def test_ac3_a_wrong_current_password_is_refused_and_attempts_are_limited(
    context: Context,
) -> None:
    wrong = (Refused, "current_password_wrong", None)
    blocked = lambda minutes: (TooManyRequests, "current_password_blocked", minutes)  # noqa: E731
    nina = person_of(context, join(context))
    omar = person_of(context, join(context, **OMAR))

    told = [outcome(change, context, nina, WRONG, now=after(2 * rank)) for rank in range(5)]
    assert told == [wrong] * 5
    # The right one too, and nothing changed: the old one still opens the account. This sign-in
    # is not blocked, and does not end the wait either.
    assert outcome(change, context, nina, now=after(9)) == blocked(14)
    assert outcome(enter, context, "nina_bio", PASSWORD, now=after(9)) == SIGNED_IN
    assert outcome(change, context, omar, now=after(9)) == CHANGED
    # Insisting did not make the wait longer.
    assert outcome(change, context, nina, now=after(22)) == blocked(1)
    assert outcome(change, context, nina, now=after(23)) == CHANGED
    assert outcome(enter, context, "nina_bio", NEW, now=after(23)) == SIGNED_IN


def test_ac4_a_new_password_too_short_is_refused_and_the_old_one_stays(context: Context) -> None:
    here = join(context)
    elsewhere = enter(context, "nina_bio")
    nina = person_of(context, here)
    just_enough = "seize caractères"
    # 15 characters as seen on screen, 16 as sent: the accent is typed apart.
    too_short = "quatre voyelle\u0301s"
    before = read_all(context.database)

    for short in ("", just_enough[:-1], too_short):
        told = outcome(change, context, nina, new=short)
        assert told == (Refused, "password_too_short", 16), short
    assert read_all(context.database) == before
    assert person_of(context, here) == person_of(context, elsewhere) == nina
    assert outcome(enter, context, "nina_bio", PASSWORD) == SIGNED_IN
    # One more character is accepted: each refusal came from the length.
    assert outcome(change, context, nina, new=just_enough) == CHANGED
    assert outcome(enter, context, "nina_bio", just_enough) == SIGNED_IN


def test_ac6_a_blocked_sign_in_does_not_prevent_the_change(context: Context) -> None:
    nina = person_of(context, join(context))
    # Someone else tries both ways in.
    for identifier in ("nina_bio", "nina@example.com"):
        for _ in range(5):
            assert outcome(enter, context, identifier, WRONG) == SIGN_IN_WRONG
        told = outcome(enter, context, identifier, PASSWORD)
        assert told == (TooManyRequests, "sign_in_blocked", 15)

    assert outcome(change, context, nina) == CHANGED
    # Once the wait is over, the change did take place.
    assert outcome(enter, context, "nina_bio", NEW, now=after(15)) == SIGNED_IN
    assert outcome(enter, context, "nina@example.com", PASSWORD, now=after(15)) == SIGN_IN_WRONG
