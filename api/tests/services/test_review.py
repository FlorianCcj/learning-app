"""CA-05, CA-08, CA-29 and CA-101, with the database."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text

from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Counts, Mode
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.decks import add_card, create_deck, edit_card, list_cards
from learning_app_api.services.review import (
    ReviewCard,
    open_review,
    overview,
    rate_card,
    reset_card,
    resume_card,
    set_new_cards_per_session,
    suspend_card,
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
    """What the app proposes: the cards due, otherwise the ones to learn (D-93)."""
    due = open_review(context, person, deck, now=now).cards
    return due or open_review(context, person, deck, mode=Mode.LEARN, now=now).cards


def grade(context, person, card, given: Grade, *, now=NOW, rating: UUID | None = None):
    return rate_card(
        context, person, rating or uuid7(), card_id=card.id, part=card.part, grade=given, now=now
    )


def rows(context: Context, table: str) -> int:
    with context.database.read() as session:
        return session.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()  # noqa: S608


def test_a_new_card_is_offered_with_its_four_possible_returns(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)

    assert (card.faces.question, card.faces.answer) == ("Q0", "R0")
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
    learning = open_review(context, person, deck, mode=Mode.LEARN, now=NOW).cards
    assert [card.id for card in learning] == [other.id, failed.id]
    later = NOW + timedelta(minutes=10)
    assert [card.id for card in offered(context, person, deck, later)] == [failed.id]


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
    review = open_review(context, person, deck, mode=Mode.LEARN, now=NOW)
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


def test_a_chosen_size_leaves_the_other_cards_due(context: Context) -> None:
    """CA-64."""
    person, deck = person_with_deck(context, cards=30)
    for card in offered(context, person, deck):
        grade(context, person, card, Grade.HARD)
    tomorrow = NOW + timedelta(days=1)
    session = open_review(context, person, deck, size=20, now=tomorrow)
    assert (len(session.cards), session.counts.due) == (20, 30)
    for card in session.cards:
        grade(context, person, card, Grade.GOOD, now=tomorrow)

    left = open_review(context, person, deck, now=tomorrow)
    assert len(left.cards) == left.counts.due == 10
    assert not {card.id for card in left.cards} & {card.id for card in session.cards}


def test_the_number_of_new_cards_is_remembered(context: Context) -> None:
    """CA-63."""
    person, deck = person_with_deck(context, cards=1)
    other, _ = person_with_deck(context)
    assert open_review(context, person, deck, now=NOW).new_cards_per_session == 20
    set_new_cards_per_session(context, person, 7)

    assert open_review(context, person, deck, now=NOW).new_cards_per_session == 7
    assert overview(context, person, now=NOW).new_cards_per_session == 7
    assert overview(context, other, now=NOW).new_cards_per_session == 20
    with pytest.raises(AccountRequired):
        set_new_cards_per_session(context, None, 7)


def test_cramming_does_not_change_the_rhythm_of_a_card_that_is_not_due(context: Context) -> None:
    """CA-11, and CA-09: a deck with nothing due can be reviewed anyway."""
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    grade(context, person, card, Grade.GOOD)
    tomorrow = NOW + timedelta(days=1)
    assert offered(context, person, deck, tomorrow) == []

    [crammed] = open_review(context, person, deck, mode=Mode.CRAM, now=tomorrow).cards
    for given in (Grade.AGAIN, Grade.HARD, Grade.EASY):
        grade(context, person, crammed, given, now=tomorrow)
    assert offered(context, person, deck, tomorrow) == []
    due = NOW + card.returns[Grade.GOOD]
    assert [found.id for found in offered(context, person, deck, due)] == [card.id]


def test_cramming_forgets_the_waits_of_the_day(context: Context) -> None:
    person, deck = person_with_deck(context, cards=2)
    failed, _ = offered(context, person, deck)
    grade(context, person, failed, Grade.AGAIN)

    cards = open_review(context, person, deck, mode=Mode.CRAM, now=NOW).cards
    assert [card.again_at for card in cards] == [None, None]
    assert cards[0].id == failed.id


def test_a_suspended_card_is_not_offered_until_i_resume_it(context: Context) -> None:
    """CA-06."""
    person, deck = person_with_deck(context, cards=2)
    card, other = offered(context, person, deck)
    grade(context, person, card, Grade.GOOD)
    due = NOW + card.returns[Grade.GOOD]
    before = open_review(context, person, deck, now=due).cards
    for _ in range(2):  # twice does no harm
        suspend_card(context, person, card.id, now=NOW)

    for mode in Mode:
        found = open_review(context, person, deck, mode=mode, now=due)
        assert card.id not in {shown.id for shown in found.cards}
        assert found.next_return is None
    assert found.counts == Counts(due=0, new=1, fragile=0, known=0, suspended=1)
    assert [shown.suspended for shown in list_cards(context, person, deck)] == [True, False]

    for _ in range(2):
        resume_card(context, person, card.id)
    assert open_review(context, person, deck, now=due).cards == before


def test_a_card_set_back_to_zero_is_new_again(context: Context) -> None:
    """CA-06."""
    person, deck = person_with_deck(context, cards=1)
    [new] = offered(context, person, deck)
    rating = uuid7()
    grade(context, person, new, Grade.EASY, rating=rating)
    assert [shown.started for shown in list_cards(context, person, deck)] == [True]
    for _ in range(2):
        reset_card(context, person, new.id)

    assert offered(context, person, deck) == [new]
    assert [shown.started for shown in list_cards(context, person, deck)] == [False]
    with pytest.raises(Refused, match="rating_not_last"):
        undo_rating(context, person, rating, now=NOW)


def test_only_someone_who_reads_a_card_can_set_it_aside(context: Context) -> None:
    lea, deck = person_with_deck(context, cards=1)
    hugo, _ = person_with_deck(context)
    [card] = offered(context, lea, deck)
    grade(context, lea, card, Grade.GOOD)

    for who in (hugo, None):
        for action in (
            lambda who=who: suspend_card(context, who, card.id, now=NOW),
            lambda who=who: resume_card(context, who, card.id),
            lambda who=who: reset_card(context, who, card.id),
        ):
            with pytest.raises(NotFound, match="card_not_found"):
                action()
    assert rows(context, "progress") == 1
    assert rows(context, "card_suspensions") == 0


def test_all_my_decks_are_reviewed_at_once(context: Context) -> None:
    person, biology = person_with_deck(context, cards=2)
    english = create_deck(context, person, "Anglais", now=NOW).deck.id
    add_card(context, person, english, front="the cell", back="la cellule", now=NOW)
    stranger, _ = person_with_deck(context, cards=4)

    everything = open_review(context, person, None, mode=Mode.LEARN, now=NOW)
    assert [card.faces.question for card in everything.cards] == ["Q0", "Q1", "the cell"]
    assert [card.deck_name for card in everything.cards] == ["Biologie", "Biologie", "Anglais"]
    grade(context, person, everything.cards[0], Grade.GOOD)

    decks = {deck.id: deck for deck in overview(context, person, now=NOW).decks}
    assert decks[biology].counts == Counts(due=0, new=1, fragile=0, known=1)
    assert decks[english].counts == Counts(due=0, new=1, fragile=0, known=0)
    assert (decks[biology].name, decks[biology].card_count) == ("Biologie", 2)
    assert len(decks) == len(overview(context, stranger, now=NOW).decks) + 1
    assert overview(context, None, now=NOW).decks == []
    assert open_review(context, None, None, now=NOW).cards == []


def test_a_rating_sent_late_counts_at_the_time_it_was_given(context: Context) -> None:
    """CA-71: given in a train, sent four hours or two days later, even twice."""
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    later = NOW + timedelta(days=2)
    for _ in range(2):
        rate_card(
            context,
            person,
            UUID(int=1),
            card_id=card.id,
            grade=Grade.GOOD,
            age=timedelta(days=2),
            now=later,
        )

    assert rows(context, "review_log") == 1
    back = NOW + card.returns[Grade.GOOD]
    assert offered(context, person, deck, back - timedelta(days=1)) == []
    assert len(offered(context, person, deck, back)) == 1


def test_a_late_rating_does_not_undo_a_newer_one(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)
    grade(context, person, card, Grade.EASY, now=NOW)
    before = open_review(context, person, deck, now=NOW).next_return
    rate_card(
        context,
        person,
        uuid7(),
        card_id=card.id,
        grade=Grade.AGAIN,
        age=timedelta(days=1),
        now=NOW,
    )

    assert open_review(context, person, deck, now=NOW).next_return == before


def test_a_rating_too_old_or_about_another_meaning_is_left_out(context: Context) -> None:
    person, deck = person_with_deck(context, cards=1)
    [card] = offered(context, person, deck)

    def late(days: int) -> None:
        rate_card(
            context,
            person,
            uuid7(),
            card_id=card.id,
            grade=Grade.GOOD,
            age=timedelta(days=days),
            now=NOW + timedelta(days=40),
        )

    with pytest.raises(Refused, match="rating_too_old"):
        late(31)
    changed = NOW + timedelta(days=20)
    edit_card(
        context,
        person,
        card.id,
        kind=Kind.ONE_WAY,
        front="x",
        back="y",
        new_meaning=True,
        now=changed,
    )
    with pytest.raises(Refused, match="rating_outdated"):
        late(21)
    late(19)
    assert rows(context, "review_log") == 1
