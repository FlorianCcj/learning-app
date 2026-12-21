"""CA-12, with the database: the work per day, nothing after the date, then the usual rhythm."""

from datetime import date, timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck

from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.decks import add_card
from learning_app_api.services.exams import (
    create_exam,
    delete_exam,
    list_exams,
    open_exam,
    preview_exam,
    read_exam,
)
from learning_app_api.services.labels import delete_label, label_card, label_deck, list_labels
from learning_app_api.services.review import open_review, rate_card, suspend_card
from learning_app_api.services.trash import delete_now

TODAY = NOW.date()


def deck_of(context: Context, person: UUID, cards: int, name: str = "Biologie") -> UUID:
    deck = new_deck(context, person, name)
    for number in range(cards):
        add_card(context, person, deck, front=f"{name} {number}", back="R", now=NOW)
    return deck


def exam(context: Context, person: UUID, days: int, *, decks=(), labels=()) -> UUID:
    return create_exam(
        context,
        person,
        "Partiel",
        TODAY + timedelta(days=days),
        deck_ids=list(decks),
        label_ids=list(labels),
        now=NOW,
    )


def test_the_work_per_day_is_announced_before_and_after(context: Context, lea: UUID) -> None:
    deck = deck_of(context, lea, 24)
    on = TODAY + timedelta(days=12)
    left, load = preview_exam(context, lea, on, deck_ids=[deck], label_ids=[], now=NOW)

    assert (left, load.card_count, load.new_per_day, load.known_per_day) == (12, 24, 2, 0)
    assert list_exams(context, lea, now=NOW) == []
    found = read_exam(context, lea, exam(context, lea, 12, decks=[deck]), now=NOW)
    assert (found.summary.load, found.decks, found.labels) == (load, ["Biologie"], [])


def test_no_card_is_left_for_after_the_exam(context: Context, lea: UUID) -> None:
    deck = deck_of(context, lea, 12)
    partiel = exam(context, lea, 6, decks=[deck])
    seen: dict[UUID, date] = {}
    for day in range(6):
        now = NOW + timedelta(days=day)
        while cards := open_exam(context, lea, partiel, now=now).review.cards:
            rate_card(context, lea, uuid7(), card_id=cards[0].id, grade=Grade.EASY, now=now)
            seen[cards[0].id] = now.date()

    assert len(seen) == 12
    assert min(seen.values()) >= TODAY + timedelta(days=3)
    assert open_exam(context, lea, partiel, now=now).review.next_return is None


def test_a_return_after_the_exam_is_announced_before_it(context: Context, lea: UUID) -> None:
    partiel = exam(context, lea, 6, decks=[deck_of(context, lea, 6)])

    assert open_exam(context, lea, partiel, now=NOW).brought_back_after == 6
    # In the last round, the next time really is after the exam.
    last_days = NOW + timedelta(days=3)
    assert open_exam(context, lea, partiel, now=last_days).brought_back_after is None


def test_after_the_date_the_cards_are_back_to_their_rhythm(context: Context, lea: UUID) -> None:
    deck = deck_of(context, lea, 2)
    partiel = exam(context, lea, 1, decks=[deck])
    for card in open_exam(context, lea, partiel, now=NOW).review.cards:
        rate_card(context, lea, uuid7(), card_id=card.id, grade=Grade.GOOD, now=NOW)

    for days in (2, 3, 40):
        now = NOW + timedelta(days=days)
        usual = open_review(context, lea, deck, now=now)
        after = open_exam(context, lea, partiel, now=now)
        assert (after.review, after.brought_back_after) == (usual, None)
        [found] = list_exams(context, lea, now=now)
        assert (found.days_left, found.load) == (1 - days, None)


def test_the_exam_does_not_change_the_progress(context: Context, lea: UUID) -> None:
    deck = deck_of(context, lea, 3)
    before = open_review(context, lea, deck, now=NOW + timedelta(days=9))
    open_exam(context, lea, exam(context, lea, 5, decks=[deck]), now=NOW)

    assert open_review(context, lea, deck, now=NOW + timedelta(days=9)) == before


def test_decks_and_labels_together_count_each_card_once(context: Context, lea: UUID) -> None:
    bio, english = deck_of(context, lea, 2), deck_of(context, lea, 3, "Anglais")
    cell = open_review(context, lea, english, mode="learn", now=NOW).cards[0].id
    label_deck(context, lea, bio, ["Partiel"], now=NOW)
    label_card(context, lea, cell, ["Partiel"], now=NOW)
    [label] = list_labels(context, lea)
    partiel = exam(context, lea, 1, decks=[bio, bio], labels=[label.id])

    assert len(open_exam(context, lea, partiel, now=NOW).review.cards) == 3
    suspend_card(context, lea, cell, now=NOW)
    assert read_exam(context, lea, partiel, now=NOW).summary.load.card_count == 2
    delete_label(context, lea, label.id, now=NOW)
    delete_now(context, lea, bio, now=NOW)
    assert read_exam(context, lea, partiel, now=NOW).summary.load.card_count == 0


def test_what_is_refused(context: Context, lea: UUID) -> None:
    deck = deck_of(context, lea, 1)
    with pytest.raises(Refused, match="exam_without_target"):
        exam(context, lea, 3)
    for days in (0, -1):
        with pytest.raises(Refused, match="exam_date_past"):
            exam(context, lea, days, decks=[deck])
    with pytest.raises(Refused, match="exam_too_far"):
        exam(context, lea, 731, decks=[deck])
    with pytest.raises(AccountRequired):
        exam(context, None, 3, decks=[deck])


def test_nobody_reaches_the_exam_of_another(context: Context, lea: UUID, hugo: UUID) -> None:
    deck = deck_of(context, lea, 1)
    label_deck(context, lea, deck, ["x"], now=NOW)
    partiel = exam(context, lea, 3, decks=[deck])

    for who in (hugo, None):
        assert list_exams(context, who, now=NOW) == []
        for action in (read_exam, open_exam):
            with pytest.raises(NotFound, match="exam_not_found"):
                action(context, who, partiel, now=NOW)
        with pytest.raises(NotFound, match="exam_not_found"):
            delete_exam(context, who, partiel)
    with pytest.raises(NotFound, match="deck_not_found"):
        exam(context, hugo, 3, decks=[deck])
    with pytest.raises(NotFound, match="label_not_found"):
        exam(context, hugo, 3, labels=[list_labels(context, lea)[0].id])
    delete_exam(context, lea, partiel)
    assert list_exams(context, lea, now=NOW) == []
