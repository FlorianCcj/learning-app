"""CA-41, CA-42, CA-54 and CA-96, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text
from tests.services.conftest import NOW, person
from tests.services.test_decks import new_deck

from learning_app_api.domain.accounts import Identity
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.accounts import (
    GuestLimits,
    Profile,
    SignedIn,
    create_account,
    delete_inactive_guests,
    ensure_test_account,
    read_profile,
    sign_in,
)
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.decks import add_card, create_deck, list_decks
from learning_app_api.services.exams import create_exam, list_exams
from learning_app_api.services.labels import label_deck, list_labels
from learning_app_api.services.review import forget_old_ratings, open_review, rate_card
from learning_app_api.services.sessions import close_session, delete_old_sessions, identify

NINA = Identity("google-1", "nina@example.com")


def join(
    context: Context, identity: Identity = NINA, *, visitor=None, pseudonym="nina_bio", **more
):
    return create_account(
        context,
        identity,
        visitor=visitor,
        pseudonym=pseudonym,
        now=NOW,
        **{"age_declared": True, "first_name": "", "last_name": ""} | more,
    )


def rows(context: Context, table: str) -> int:
    with context.database.read() as session:
        return session.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()  # noqa: S608


def test_an_account_needs_a_free_pseudonym_but_no_name(context: Context) -> None:
    assert sign_in(context, NINA, visitor=None, now=NOW) is None
    for pseudonym in ("", "a", "x y z"):
        with pytest.raises(Refused, match="pseudonym_invalid"):
            join(context, pseudonym=pseudonym)
    assert rows(context, "users") == 0
    nina = identify(context, join(context).token, now=NOW)

    profile = Profile("nina_bio", "nina@example.com", None, None, 0, has_password=False)
    assert read_profile(context, nina, now=NOW) == profile
    with pytest.raises(Refused, match="pseudonym_taken"):
        join(context, Identity("google-2", "other@example.com"), pseudonym="@NINA_bio")
    assert rows(context, "users") == 1


def test_without_the_age_nothing_is_kept(context: Context) -> None:
    with pytest.raises(Refused) as refused:
        join(context, age_declared=False)

    assert (refused.value.code, refused.value.limit) == ("age_not_declared", 15)
    assert rows(context, "users") == rows(context, "sessions") == 0


def test_signing_in_again_finds_the_same_account(context: Context) -> None:
    first = identify(context, join(context).token, now=NOW)
    moved = Identity(NINA.google_id, "nina@new.example.com")
    again = sign_in(context, moved, visitor=None, now=NOW)
    assert again and identify(context, again.token, now=NOW) == first
    assert read_profile(context, first, now=NOW).email == "nina@new.example.com"
    # Two tabs that create the same account at once.
    assert identify(context, join(context, pseudonym="other").token, now=NOW) == first


def test_a_closed_session_opens_nothing(context: Context) -> None:
    token = join(context).token
    close_session(context, token)
    close_session(context, None)
    assert identify(context, token, now=NOW) is None


def test_what_was_made_without_an_account_is_on_the_account(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea, "Biologie")
    card = add_card(context, lea, deck, front="ADN", back="noyau", now=NOW).id
    rate_card(context, lea, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    label_deck(context, lea, deck, ["Partiel"], now=NOW)
    exam_on = NOW.date() + timedelta(days=5)
    create_exam(context, lea, "Bac", exam_on, deck_ids=[deck], label_ids=[], now=NOW)
    before = open_review(context, lea, deck, now=NOW)
    signed_in = join(context, visitor=lea)
    nina = identify(context, signed_in.token, now=NOW)

    assert signed_in.added_decks == 2
    assert sorted(found.name for found in list_decks(context, nina)) == ["Biologie", "Premier deck"]
    assert open_review(context, nina, deck, now=NOW) == before
    assert [label.name for label in list_labels(context, nina)] == ["Partiel"]
    assert [exam.name for exam in list_exams(context, nina, now=NOW)] == ["Bac"]
    assert read_profile(context, lea, now=NOW) is None
    assert rows(context, "users") == 1


def test_a_second_session_is_added_without_merging_the_decks(context: Context) -> None:
    join(context, visitor=person(context))
    signed_in = sign_in(context, NINA, visitor=person(context), now=NOW)
    nina = identify(context, signed_in.token, now=NOW)

    assert [deck.name for deck in list_decks(context, nina)] == ["Premier deck"] * 2


def test_signing_in_over_another_account_takes_nothing_from_it(context: Context) -> None:
    nina = identify(context, join(context, visitor=person(context)).token, now=NOW)
    other = join(context, Identity("google-2", "b@example.com"), pseudonym="bob", visitor=nina)

    assert other.added_decks == 0
    assert len(list_decks(context, nina)) == 1


def test_the_account_keeps_its_own_progress_on_a_card_known_by_both(
    context: Context, lea: UUID
) -> None:
    """D-137. Only a reading link will make it possible; the rule is here already."""
    deck = new_deck(context, lea, "Biologie")
    card = add_card(context, lea, deck, front="ADN", back="noyau", now=NOW).id
    rate_card(context, lea, uuid7(), card_id=card, grade=Grade.AGAIN, now=NOW)
    nina = identify(context, join(context).token, now=NOW)
    with context.database.write() as session:
        session.execute(
            text("UPDATE decks SET creator_id = (SELECT id FROM users WHERE kind = 'account')")
        )
    rate_card(context, nina, uuid7(), card_id=card, grade=Grade.EASY, now=NOW)
    hers = open_review(context, nina, deck, now=NOW).next_return
    sign_in(context, NINA, visitor=lea, now=NOW)

    assert open_review(context, nina, deck, now=NOW).next_return == hers
    assert rows(context, "progress") == 1


def test_a_guest_is_told_before_the_card_limit(make_settings, database_url: str) -> None:
    context = Context.open(make_settings(database_url=database_url, guest_max_cards=2))
    lea = person(context)
    deck = new_deck(context, lea)
    for front in "ab":
        add_card(context, lea, deck, front=front, back="R", now=NOW)
    with pytest.raises(Refused) as refused:
        add_card(context, lea, deck, front="c", back="R", now=NOW)

    assert (refused.value.code, refused.value.limit) == ("guest_cards_limit", 2)
    assert read_profile(context, lea, now=NOW) == GuestLimits(2, 2, 30, nearly_deleted=False)
    nina = identify(context, join(context, visitor=lea).token, now=NOW)
    add_card(context, nina, deck, front="c", back="R", now=NOW)


def test_a_guest_is_warned_when_coming_back_just_in_time(context: Context) -> None:
    token = create_deck(context, None, "Bio", now=NOW).new_session
    soon = NOW + timedelta(days=22)
    assert not read_profile(context, identify(context, token, now=soon), now=soon).nearly_deleted
    late = soon + timedelta(days=24)
    lea = identify(context, token, now=late)

    assert read_profile(context, lea, now=late).nearly_deleted
    assert not read_profile(context, lea, now=late + timedelta(days=2)).nearly_deleted


def test_an_inactive_guest_disappears_with_everything(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW).id
    rate_card(context, lea, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    label_deck(context, lea, deck, ["x"], now=NOW)
    account = identify(context, join(context, visitor=person(context)).token, now=NOW)

    assert delete_inactive_guests(context, NOW + timedelta(days=29)) == 0
    later = NOW + timedelta(days=31)
    assert (delete_inactive_guests(context, later), delete_old_sessions(context, later)) == (1, 1)
    assert len(list_decks(context, account)) == 1
    for table in ("cards", "progress", "review_log", "labels", "label_items"):
        assert rows(context, table) == 0


def test_old_ratings_are_forgotten_but_not_the_progress(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW).id
    rate_card(context, lea, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)

    assert forget_old_ratings(context, NOW + timedelta(days=364)) == 0
    assert forget_old_ratings(context, NOW + timedelta(days=366)) == 1
    assert (rows(context, "review_log"), rows(context, "progress")) == (0, 1)


def test_without_authentication_there_is_one_test_person(context: Context) -> None:
    assert ensure_test_account(context, now=NOW) == ensure_test_account(context, now=NOW)
    assert isinstance(join(context), SignedIn)
