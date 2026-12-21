"""Two people can review the same card: each one only finds their own data."""

from datetime import UTC, datetime
from uuid import uuid7

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.review.schedule import Grade, Rules, rate
from learning_app_api.store import decks, review, sessions
from learning_app_api.store.engine import Database

NOW = datetime(2026, 12, 20, 12, tzinfo=UTC)
RULES = Rules(day_start_hour_utc=2, again_minutes=10, retention=0.9)


def test_the_progress_of_others_on_the_same_card_is_not_mine(database: Database) -> None:
    with database.write() as session:
        lea, hugo = (sessions.add_person(session, kind="guest", now=NOW).id for _ in range(2))
        deck = decks.add_deck(session, lea, "Biologie", now=NOW)
        card = decks.add_card(session, deck, lea, Content(Kind.BOTH_WAYS, "Q", "R"), now=NOW)
        key = (card.id, "front")
        hers, his = (rate(None, grade, now=NOW, rules=RULES) for grade in (Grade.GOOD, Grade.AGAIN))
        for person, grade, after in [(lea, Grade.GOOD, hers), (hugo, Grade.AGAIN, his)]:
            review.add_rating(session, person, uuid7(), key=key, grade=grade, after=after, now=NOW)
        review.suspend(session, hugo, card.id, now=NOW)

        assert review.progress_in(session, lea, [deck.id], []) == ({key: hers}, set())
        assert review.progress_in(session, hugo, [deck.id], []) == (
            {key: his},
            {key},
        )
        assert review.suspended_in(session, lea, [deck.id], []) == set()

        review.resume(session, lea, card.id)
        review.delete_progress(session, lea, card.id)
        assert review.suspended_in(session, hugo, [deck.id], []) == {card.id}
        assert review.progress_in(session, hugo, [deck.id], [])[0] == {key: his}
