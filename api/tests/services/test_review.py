"""CA-05, CA-08, CA-29 and CA-101, with the database."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text

from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.decks import add_card, create_deck
from learning_app_api.services.review import (
    ReviewCard,
    open_review,
    rate_card,
    undo_rating,
)
from learning_app_api.services.sessions import identify

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)


def person_with_deck(context: Context, cards: int = 0) -> tuple[UUID, UUID]:
    created = create_deck(context, None, "Biologie", now=NOW)
    person = identify(context, created.new_session, now=NOW)
    assert person
    for number in range(cards):
        add_card(context, person, created.deck.id, front=f"Q{number}", back=f"R{number}", now=NOW)
    return person, created.deck.id


def offered(context: Context, person: UUID, deck: UUID, now: datetime = NOW) -> list[ReviewCard]:
    return open_review(context, person, deck, now=now).cards


def grade(context, person, card, given: Grade, *, now=NOW, rating: UUID | None = None):
    return rate_card(context, person, rating or uuid7(), card_id=card.id, grade=given, now=now)


def rows(context: Context, table: str) -> int:
    with context.database.read() as session:
        return session.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()  # noqa: S608


def test_a_new_card_is_offered_with_its_four_possible_returns(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)

    assert (card.front, card.back) == ("Q0", "R0")
    assert card.returns[Grade.AGAIN] == timedelta(minutes=10)
    assert (
        timedelta() < card.returns[Grade.HARD] < card.returns[Grade.GOOD] < card.returns[Grade.EASY]
    )


@pytest.mark.parametrize("given", [Grade.HARD, Grade.GOOD, Grade.EASY])
def test_the_announced_return_is_the_one_that_applies(context: Context, given: Grade) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    grade(context, person, card, given)
    back = NOW + card.returns[given]

    assert offered(context, person, deck, back - timedelta(days=1)) == []
    assert [found.id for found in offered(context, person, deck, back)] == [card.id]


def test_a_failed_card_comes_back_in_the_day(context: Context) -> None:
    person, deck = person_with_deck(context, cards=2)
    failed, other = offered(context, person, deck)
    answer = grade(context, person, failed, Grade.AGAIN)

    assert answer.again_at == NOW + timedelta(minutes=10)
    assert [card.id for card in offered(context, person, deck)] == [other.id]
    later = NOW + timedelta(minutes=10)
    assert {card.id for card in offered(context, person, deck, later)} == {failed.id, other.id}


def test_undoing_gives_the_card_back_as_it_was(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [new] = offered(context, person, deck)
    first = uuid7()
    grade(context, person, new, Grade.GOOD, rating=first)
    due = NOW + new.returns[Grade.GOOD]
    [known] = offered(context, person, deck, due)
    second = uuid7()
    grade(context, person, known, Grade.AGAIN, now=due, rating=second)

    assert undo_rating(context, person, second, now=due) == known
    assert offered(context, person, deck, due) == [known]
    assert undo_rating(context, person, first, now=NOW) == new
    assert rows(context, "progress") == rows(context, "review_log") == 0


def test_only_the_last_rating_of_a_card_can_be_undone(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    first = uuid7()
    grade(context, person, card, Grade.AGAIN, rating=first)
    grade(context, person, card, Grade.GOOD)

    with pytest.raises(Refused) as refusal:
        undo_rating(context, person, first, now=NOW)
    assert refusal.value.code == "rating_not_last"
    assert rows(context, "review_log") == 2


def test_a_rating_sent_twice_counts_once(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    rating = uuid7()
    once = grade(context, person, card, Grade.GOOD, rating=rating)

    assert grade(context, person, card, Grade.GOOD, rating=rating) == once
    assert rows(context, "review_log") == 1


def test_night_ratings_count_for_the_day_before(context: Context) -> None:
    """CA-101: "hard" brings a new card back the next day, which starts at 2 h UTC."""
    person, deck = person_with_deck(context, cards=2)
    early, late = offered(context, person, deck)
    assert early.returns[Grade.HARD] == timedelta(days=1)
    grade(context, person, early, Grade.HARD, now=datetime(2026, 12, 20, 1, 59, tzinfo=UTC))
    after_two = datetime(2026, 12, 20, 2, 1, tzinfo=UTC)
    grade(context, person, late, Grade.HARD, now=after_two)

    assert [card.id for card in offered(context, person, deck, after_two)] == [early.id]
    next_day = after_two + timedelta(days=1)
    assert {card.id for card in offered(context, person, deck, next_day)} == {early.id, late.id}


def test_my_progress_is_mine(context: Context) -> None:
    lea, deck = person_with_deck(context, cards=1)
    hugo, _ = person_with_deck(context)
    [card] = offered(context, lea, deck)
    rating = uuid7()
    grade(context, lea, card, Grade.GOOD, rating=rating)

    for who in (hugo, None):
        with pytest.raises(NotFound, match="deck_not_found"):
            open_review(context, who, deck, now=NOW)
        with pytest.raises(NotFound, match="card_not_found"):
            grade(context, who, card, Grade.AGAIN)
        with pytest.raises(NotFound, match="rating_not_found"):
            undo_rating(context, who, rating, now=NOW)
    with pytest.raises(NotFound, match="card_not_found"):
        rate_card(context, hugo, uuid7(), card_id=uuid7(), grade=Grade.GOOD, now=NOW)
    assert rows(context, "review_log") == 1


def test_an_identifier_already_used_by_someone_else_tells_nothing(context: Context) -> None:
    lea, hers = person_with_deck(context, cards=1)
    hugo, his = person_with_deck(context, cards=1)
    rating = uuid7()
    grade(context, lea, offered(context, lea, hers)[0], Grade.GOOD, rating=rating)
    grade(context, hugo, offered(context, hugo, his)[0], Grade.GOOD, rating=rating)

    assert rows(context, "review_log") == 2


def test_the_end_of_a_session_says_when_cards_come_back(context: Context) -> None:
    person, deck = person_with_deck(context, cards=3)
    assert open_review(context, person, deck, now=NOW).next_return is None
    cards = offered(context, person, deck)
    for card in cards[:2]:
        grade(context, person, card, Grade.GOOD)
    grade(context, person, cards[2], Grade.EASY)

    ended = open_review(context, person, deck, now=NOW)
    assert ended.cards == []
    assert ended.next_return == (cards[0].returns[Grade.GOOD].days, 2)


def test_grades_are_explained_until_the_first_rating(context: Context) -> None:
    person, deck = person_with_deck(context, cards=2)
    review = open_review(context, person, deck, now=NOW)
    assert review.first_time
    grade(context, person, review.cards[0], Grade.GOOD)

    assert not open_review(context, person, deck, now=NOW).first_time


def test_progress_survives_a_restart(context: Context) -> None:
    person, deck = person_with_deck(context, cards=2)
    rated, other = offered(context, person, deck)
    grade(context, person, rated, Grade.GOOD)
    due = NOW + rated.returns[Grade.GOOD]
    before = offered(context, person, deck, due)
    context.database.engine.dispose()

    restarted = Context.open(context.settings)
    assert [card.id for card in offered(restarted, person, deck)] == [other.id]
    assert offered(restarted, person, deck, due) == before
