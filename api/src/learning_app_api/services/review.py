from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate, returns
from learning_app_api.domain.review.session import next_return, to_review
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.decks import readable_deck
from learning_app_api.store import decks as deck_store
from learning_app_api.store import review as store
from learning_app_api.store.tables import Card


@dataclass(frozen=True)
class ReviewCard:
    id: UUID
    front: str
    back: str
    # How long before the card comes back, for each grade.
    returns: dict[Grade, timedelta]
    # Set while a failed card has to come back within the day.
    again_at: datetime | None


@dataclass(frozen=True)
class Review:
    cards: list[ReviewCard]
    # The next cards that come back: in how many days, and how many.
    next_return: tuple[int, int] | None
    # This person never rated a card: the grades have to be explained (D-105).
    first_time: bool


def open_review(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> Review:
    rules = _rules(context)
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        progress = store.progress_in(session, person, deck)
        cards = {card.id: card for card in deck_store.cards_of(session, deck)}
        offered = to_review({key: progress.get(key) for key in cards}, now=now, rules=rules)
        return Review(
            [_shown(cards[key], progress.get(key), now, rules) for key in offered],
            next_return(progress.values(), now=now, rules=rules),
            first_time=not store.has_progress(session, person),
        )


def rate_card(
    context: Context,
    person: UUID | None,
    rating_id: UUID,
    *,
    card_id: UUID,
    grade: Grade,
    now: datetime,
) -> ReviewCard:
    """Being able to read a card is enough to review it: the progress is one's own."""
    rules = _rules(context)
    with context.database.write() as session:
        card = _readable_card(session, person, card_id)
        found = store.find_progress(session, person, card_id)
        progress = found[0] if found else None
        if store.find_rating(session, person, rating_id) is None:
            progress = rate(progress, grade, now=now, rules=rules)
            store.add_rating(
                session, person, rating_id, card_id=card_id, grade=grade, after=progress, now=now
            )
        return _shown(card, progress, now, rules)


def undo_rating(
    context: Context, person: UUID | None, rating_id: UUID, *, now: datetime
) -> ReviewCard:
    """Only the last rating of a card: the others are already counted in the next ones."""
    rules = _rules(context)
    with context.database.write() as session:
        rating = store.find_rating(session, person, rating_id) if person else None
        if rating is None:
            raise NotFound("rating_not_found")
        card = _readable_card(session, person, rating.card_id)
        found = store.find_progress(session, person, card.id)
        if found is None or found[1] != rating_id:
            raise Refused("rating_not_last")
        store.take_back(session, rating)
        back = store.find_progress(session, person, card.id)
        return _shown(card, back[0] if back else None, now, rules)


def _rules(context: Context) -> Rules:
    settings = context.settings
    return Rules(settings.day_start_hour_utc, settings.again_minutes, settings.fsrs_retention)


def _readable_card(session: Session, person: UUID | None, card_id: UUID) -> Card:
    card = deck_store.find_card(session, card_id)
    if card is None:
        raise NotFound("card_not_found")
    try:
        readable_deck(session, person, card.deck_id)
    except NotFound:
        raise NotFound("card_not_found") from None
    return card


def _shown(card: Card, progress: Progress | None, now: datetime, rules: Rules) -> ReviewCard:
    return ReviewCard(
        card.id,
        card.front,
        card.back,
        returns(progress, now=now, rules=rules),
        progress.again_at if progress else None,
    )
