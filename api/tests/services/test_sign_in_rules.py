"""s46: what the acceptance tests of `test_passwords.py`, which are frozen, do not cover."""

import unicodedata
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_passwords import (
    SIGNED_IN,
    WRONG,
    enter,
    join,
    outcome,
    person_of,
)
from tests.whole_database import read_all

from learning_app_api.domain.accounts import Identity
from learning_app_api.services import accounts
from learning_app_api.services.accounts import create_account, read_profile, sign_in
from learning_app_api.services.context import Context, Refused, TooManyRequests
from learning_app_api.services.groups import (
    answer_invitation,
    cancel_invitation,
    create_group,
    my_invitations,
    read_group,
)
from learning_app_api.services.notifications import Opens, list_notifications


def join_with_google(context: Context, identity: Identity, pseudonym: str = "nina_g"):
    return create_account(
        context,
        identity,
        visitor=None,
        age_declared=True,
        pseudonym=pseudonym,
        first_name="",
        last_name="",
        now=NOW,
    )


def test_an_attempt_counts_before_the_password_is_checked(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In its own transaction: a check that fails, or that is still running, does not hide it."""
    blocked = (TooManyRequests, "sign_in_blocked", 15)

    def crash(*_: object) -> bool:
        raise MemoryError

    monkeypatch.setattr(accounts, "matches", crash)
    for _ in range(5):
        with pytest.raises(MemoryError):
            enter(context, "nina_bio")
    assert outcome(enter, context, "nina_bio") == blocked

    # Eight at once. The five that are checked wait for each other there: none of them may hold
    # the database meanwhile.
    together = Barrier(5)

    def check(*_: object) -> bool:
        together.wait(timeout=10)
        return False

    monkeypatch.setattr(accounts, "matches", check)
    with ThreadPoolExecutor(8) as pool:
        told = list(pool.map(lambda _: outcome(enter, context, "sam", WRONG), range(8)))
    assert sorted(told, key=str) == sorted(
        [(Refused, "sign_in_wrong", None)] * 5 + [blocked] * 3, key=str
    )


def test_the_right_password_forgets_the_mistakes(context: Context) -> None:
    join(context)
    for _ in range(2):
        for _ in range(4):
            assert outcome(enter, context, "nina_bio", WRONG)[1] == "sign_in_wrong"
        assert outcome(enter, context, "nina_bio") == SIGNED_IN


def test_a_password_has_a_greatest_length(context: Context) -> None:
    """In characters as seen on screen: the accent of each `é` is typed apart here."""
    longest = "e\u0301" * 128
    told = outcome(join, context, password=longest + "a")

    assert told == (Refused, "password_too_long", 128)
    join(context, password=longest)
    assert outcome(enter, context, "nina_bio", longest) == SIGNED_IN
    # Not cut: the end counts too.
    assert outcome(enter, context, "nina_bio", longest + "a")[1] == "sign_in_wrong"


def test_a_password_far_too_long_is_refused_unread(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The services too, whoever calls them: nothing reworks a text whose size is not known."""
    join(context)
    normalize, reworked = unicodedata.normalize, []

    def record(form: str, text: str) -> str:
        reworked.append(len(text))
        return normalize(form, text)

    monkeypatch.setattr(unicodedata, "normalize", record)
    password = "a" * 5000
    told = outcome(join, context, pseudonym="sam", email="sam@example.com", password=password)
    assert told == (Refused, "password_too_long", 128)
    for identifier in ("nina_bio", "personne"):
        assert outcome(enter, context, identifier, password) == (Refused, "sign_in_wrong", None)
    # The names were read, not the password.
    assert reworked
    assert max(reworked) < 1024


def test_google_does_not_take_the_address_of_someone_else(context: Context, alice: UUID) -> None:
    join(context)
    before = read_all(context.database)
    told = outcome(join_with_google, context, Identity("google-nina", "nina@example.com"))
    assert told == (Refused, "email_taken", None)
    assert read_all(context.database) == before

    # Alice's address changed at Google for one that is taken here: she still enters.
    moved = Identity("google-alice_d", "nina@example.com")
    again = sign_in(context, moved, visitor=None, now=NOW)
    assert again
    assert person_of(context, again) == alice
    assert read_profile(context, alice, now=NOW).email == "alice_d@example.com"


def test_entering_a_group_leaves_the_invitation_of_an_unproved_address(
    context: Context, alice: UUID
) -> None:
    """It is for the real holder of the address, who is maybe someone else (D-163)."""
    nina = person_of(context, join(context))
    omar = account(context, "omar")
    invited = "nina_bio\nnina@example.com\nomar\nomar@example.com"
    group = create_group(context, alice, "Classe", invited, now=NOW)

    for person in (nina, omar):
        mine = my_invitations(context, person, now=NOW)[0]
        answer_invitation(context, person, mine.id, accept=True, show_name=False, now=NOW)

    content = read_group(context, alice, group, now=NOW)
    assert {member.pseudonym for member in content.members} == {"nina_bio", "omar"}
    # Google gave his address to Omar: the invitation sent to it has no use any more.
    assert [left.to for left in content.invitations] == ["nina@example.com"]


def test_an_unproved_address_does_not_open_the_group_of_a_notification(
    context: Context, alice: UUID
) -> None:
    nina = person_of(context, join(context))
    omar = account(context, "omar")
    invited = "nina_bio\nnina@example.com\nomar\nomar@example.com"
    group = create_group(context, alice, "Classe", invited, now=NOW)

    def targets(person: UUID | None) -> set[tuple[Opens, UUID] | None]:
        return {shown.target for shown in list_notifications(context, person, size=20)}

    assert targets(nina) == targets(omar) == {(Opens.GROUP, group)}
    for sent in read_group(context, alice, group, now=NOW).invitations:
        if sent.to in ("nina_bio", "omar"):
            cancel_invitation(context, alice, sent.id)

    # Only the invitations sent to their addresses are left.
    assert (targets(nina), targets(omar)) == ({None}, {(Opens.GROUP, group)})
