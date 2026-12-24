"""s46: an account that opens with a password, with the database (D-159, D-163)."""

from datetime import datetime, timedelta
from uuid import UUID, uuid7

import pytest
from fastapi.testclient import TestClient
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck, rows
from tests.whole_database import places_of, read_all

from learning_app_api.auth import access
from learning_app_api.domain.access.right import Right
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.account_deletion import delete_account, erase_accounts
from learning_app_api.services.accounts import (
    Profile,
    SignedIn,
    read_profile,
    sign_in_with_password,
    sign_up,
)
from learning_app_api.services.context import (
    Context,
    NotFound,
    Refused,
    TooManyRequests,
    UseCaseError,
)
from learning_app_api.services.decks import add_card, list_decks, read_deck
from learning_app_api.services.groups import (
    answer_invitation,
    create_group,
    my_invitations,
    read_group,
)
from learning_app_api.services.notifications import list_notifications
from learning_app_api.services.review import open_review, rate_card
from learning_app_api.services.sessions import identify
from learning_app_api.services.sharing import TargetKind, share

# Made up for these tests. The accent can be typed in two ways that look the same.
PASSWORD = "été-aux-chevaux-verts"  # noqa: S105
SAME_PASSWORD = "e\u0301te\u0301-aux-chevaux-verts"  # noqa: S105
WRONG = "trois-vaches-bleues-17"
SIGNED_IN = ("signed in", None)


def join(context: Context, *, visitor: UUID | None = None, now: datetime = NOW, **changes):
    answers = {
        "age_declared": True,
        "pseudonym": "nina_bio",
        "email": "nina@example.com",
        "password": PASSWORD,
    }
    return sign_up(context, visitor=visitor, now=now, **answers | changes)


def enter(
    context: Context, identifier: str, password: str = PASSWORD, *, now: datetime = NOW
) -> SignedIn:
    """From another device."""
    return sign_in_with_password(
        context, identifier=identifier, password=password, visitor=None, now=now
    )


def outcome(use_case, *args, **options) -> tuple[object, ...]:
    """What the person is told."""
    try:
        use_case(*args, **options)
    except UseCaseError as refusal:
        return type(refusal), refusal.code, refusal.limit
    return SIGNED_IN


def person_of(context: Context, signed_in: SignedIn, *, now: datetime = NOW) -> UUID | None:
    return identify(context, signed_in.token, now=now)


def studied_deck(context: Context, person: UUID) -> UUID:
    deck = new_deck(context, person, "Biologie")
    card = add_card(context, person, deck, front="ADN", back="noyau", now=NOW).id
    rate_card(context, person, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    return deck


def test_ac3_signing_up_keeps_the_decks_and_the_progress(context: Context, lea: UUID) -> None:
    deck = studied_deck(context, lea)
    before = open_review(context, lea, deck, now=NOW)
    signed_in = join(context, visitor=lea)
    nina = person_of(context, signed_in)

    assert signed_in.added_decks == 2
    assert sorted(found.name for found in list_decks(context, nina)) == ["Biologie", "Premier deck"]
    assert open_review(context, nina, deck, now=NOW) == before
    assert rows(context, "progress") == 1
    assert read_profile(context, nina, now=NOW) == Profile(
        "nina_bio", "nina@example.com", None, None, 0
    )
    assert rows(context, "users") == 1


def test_ac4_a_sign_up_with_something_missing_keeps_nothing(context: Context, lea: UUID) -> None:
    before = read_all(context.database)
    just_enough = "seize caracteres"
    told = [
        outcome(join, context, visitor=lea, **missing)[1]
        for missing in (
            {"age_declared": False},
            {"pseudonym": ""},
            {"email": ""},
            {"email": "nina"},
            {"password": ""},
            {"password": just_enough[:-1]},
        )
    ]

    assert told == [
        "age_not_declared",
        "pseudonym_invalid",
        "email_invalid",
        "email_invalid",
        "password_too_short",
        "password_too_short",
    ]
    assert read_all(context.database) == before
    short = outcome(join, context, visitor=lea, password=just_enough[:-1])
    assert short == (Refused, "password_too_short", 16)
    # The same one with nothing missing is accepted: each refusal came from what was missing.
    assert join(context, visitor=lea, password=just_enough).added_decks == 1


def test_ac5_a_pseudonym_or_an_address_is_used_once_whatever_the_capitals(
    context: Context, alice: UUID
) -> None:
    join(context)
    before = read_all(context.database)
    told = [
        outcome(join, context, **taken)[:2]
        for taken in (
            {"pseudonym": "Nina_BIO", "email": "other@example.com"},
            {"pseudonym": "other", "email": " NINA@Example.com "},
            # The address of an account that Google opened.
            {"pseudonym": "other", "email": "Alice_D@example.com"},
        )
    ]

    assert told == [
        (Refused, "pseudonym_taken"),
        (Refused, "email_taken"),
        (Refused, "email_taken"),
    ]
    assert read_all(context.database) == before
    assert outcome(join, context, pseudonym="other", email="other@example.com") == SIGNED_IN
    assert rows(context, "users") == 3


def test_ac6_the_pseudonym_or_the_address_opens_the_same_account(
    context: Context, lea: UUID
) -> None:
    deck = studied_deck(context, lea)
    before = open_review(context, lea, deck, now=NOW)
    first = join(context, visitor=lea)

    for identifier in ("nina_bio", "@Nina_Bio", "nina@example.com", " NINA@Example.com"):
        again = enter(context, identifier, SAME_PASSWORD)
        found = person_of(context, again)
        assert {deck.name for deck in list_decks(context, found)} == {"Biologie", "Premier deck"}
        assert open_review(context, found, deck, now=NOW) == before
        assert found == person_of(context, first)
        assert again.token != first.token


def test_ac8_too_many_attempts_block_the_typed_identifier_for_a_while(context: Context) -> None:
    late = NOW.replace(hour=23, minute=55)
    after = lambda minutes: late + timedelta(minutes=minutes)  # noqa: E731
    wrong = (Refused, "sign_in_wrong", None)
    blocked = lambda minutes: (TooManyRequests, "sign_in_blocked", minutes)  # noqa: E731
    join(context, now=late)

    def attempts(*spellings: str) -> list[tuple[object, ...]]:
        """Five wrong ones from 23:55 to 0:03, then the right password at 0:04 and at 0:17."""
        told = [
            outcome(enter, context, spelling, WRONG, now=after(2 * rank))
            for rank, spelling in enumerate(spellings)
        ]
        return told + [
            outcome(enter, context, spellings[0], now=after(minutes)) for minutes in (9, 22)
        ]

    # A refused attempt does not make the wait longer.
    expected = [wrong] * 5 + [blocked(14), blocked(1)]
    known = attempts("nina_bio", "@Nina_Bio", "NÍNA_bio", " nina_bio ", "ni\u0301na_BIO")
    assert known == expected
    assert attempts("personne", "@Personne", "PÉRSONNE", " personne ", "pe\u0301rsonne") == expected
    # The block says nothing of the address that goes with the pseudonym, nor the other way.
    assert outcome(enter, context, "nina@example.com", now=after(22)) == SIGNED_IN
    assert outcome(enter, context, "nina_bio", now=after(23)) == SIGNED_IN
    for _ in range(5):
        assert outcome(enter, context, "Nina@example.com", WRONG, now=after(24)) == wrong
    assert outcome(enter, context, "nina@example.com", now=after(24)) == blocked(15)
    assert outcome(enter, context, "nina_bio", now=after(24)) == SIGNED_IN


def test_ac10_an_unverified_address_receives_nothing(context: Context, alice: UUID) -> None:
    def send(deck_name: str, group_name: str) -> tuple[UUID, UUID]:
        """To an address that nobody proved, and to one that Google gave."""
        addresses = ("nina@example.com", "omar@example.com")
        deck = new_deck(context, alice, deck_name)
        for address in addresses:
            share(context, alice, TargetKind.DECK, deck, address, Right.READ, now=NOW)
        return deck, create_group(context, alice, group_name, "\n".join(addresses), now=NOW)

    def received(person: UUID | None) -> tuple[set[str], set[str], set[str]]:
        return (
            {deck.name for deck in list_decks(context, person)},
            {invitation.group_name for invitation in my_invitations(context, person, now=NOW)},
            {str(shown.params["name"]) for shown in list_notifications(context, person, size=20)},
        )

    first = send("Avant", "Classe avant")
    nina = person_of(context, join(context))
    omar = account(context, "omar")
    second = send("Après", "Classe après")

    # The account is there, and its bell is empty.
    assert read_profile(context, nina, now=NOW) == Profile(
        "nina_bio", "nina@example.com", None, None, 0
    )
    assert received(nina) == (set(), set(), set())
    for deck, group in (first, second):
        with pytest.raises(NotFound):
            read_deck(context, nina, deck, now=NOW)
        with pytest.raises(NotFound):
            read_group(context, nina, group, now=NOW)
        sent = read_group(context, alice, group, now=NOW).invitations
        assert len(sent) == 2
        for invitation in sent:
            with pytest.raises(NotFound):
                answer_invitation(
                    context, nina, invitation.id, accept=True, show_name=False, now=NOW
                )
    decks, groups, told = received(omar)
    assert (decks, groups) == ({"Avant", "Après"}, {"Classe avant", "Classe après"})
    assert told >= decks


def test_ac11_an_account_being_deleted_can_only_cancel_then_leaves_nothing(
    context: Context, make_client, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The routes ask what time it is: the same as here.
    monkeypatch.setattr(access, "now", lambda: NOW)
    nina = person_of(context, join(context))
    assert places_of(context.database, "$argon2id$") == {("users", "password_hash")}
    erased_at = delete_account(context, nina, {}, now=NOW)

    browser: TestClient = make_client()
    browser.cookies.set("session", enter(context, "nina_bio").token)
    refused = browser.get("/api/decks")
    assert (refused.status_code, refused.json()) == (403, {"detail": "account_being_deleted"})
    assert read_profile(context, nina, now=NOW).erase_at == erased_at
    assert browser.delete("/api/me/deletion").status_code == 204
    assert browser.get("/api/decks").status_code == 200

    delete_account(context, nina, {}, now=NOW)
    assert erase_accounts(context, erased_at) == 1
    for gone in ("$argon2id$", "nina@example.com", "nina_bio"):
        assert places_of(context.database, gone) == set()
    told = outcome(enter, context, "nina@example.com", now=erased_at)
    assert told == (Refused, "sign_in_wrong", None)
    other = person_of(context, join(context, now=erased_at), now=erased_at)
    assert read_profile(context, other, now=erased_at).email == "nina@example.com"
    assert other != nina
