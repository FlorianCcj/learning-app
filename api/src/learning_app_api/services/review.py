from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate, returns
from learning_app_api.domain.review.session import Counts, Mode, count, next_return, select
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.decks import readable_deck, readable_decks
from learning_app_api.store import decks as deck_store
from learning_app_api.store import review as store
from learning_app_api.store.tables import Card, Deck


@dataclass(frozen=True)
class ReviewCard:
    id: UUID
    deck_name: str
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
    counts: Counts
    new_cards_per_session: int


@dataclass(frozen=True)
class DeckProgress:
    id: UUID
    name: str
    card_count: int
    counts: Counts


@dataclass(frozen=True)
class Overview:
    decks: list[DeckProgress]
    new_cards_per_session: int


@dataclass(frozen=True)
class _Cards:
    """The cards of some decks, as one person sees them."""

    decks: dict[UUID, UUID]
    # Without the suspended cards: no mode offers them (D-58).
    progress: dict[UUID, Progress | None]
    failed: set[UUID]
    suspended: set[UUID]


def open_review(
    context: Context,
    person: UUID | None,
    deck_id: UUID | None,
    *,
    mode: Mode = Mode.DUE,
    size: int | None = None,
    now: datetime,
) -> Review:
    """The cards of one deck, or of all my decks."""
    rules = _rules(context)
    with context.database.read() as session:
        if deck_id:
            decks = [readable_deck(session, person, deck_id)]
        else:
            decks = readable_decks(session, person) if person else []
        if person is None:
            return Review([], None, True, Counts(), context.settings.new_cards_per_session)
        cards = _cards_in(session, person, decks)
        offered = select(cards.progress, mode, failed=cards.failed, size=size, now=now, rules=rules)
        contents = deck_store.find_cards(session, offered)
        names = {deck.id: deck.name for deck in decks}
        shown = [
            _shown(contents[key], names[cards.decks[key]], cards.progress[key], now, rules)
            for key in offered
        ]
        if mode is Mode.CRAM:
            # Cramming starts over: no card waits for later in the day (D-50).
            shown = [replace(card, again_at=None) for card in shown]
        return Review(
            shown,
            next_return(filter(None, cards.progress.values()), now=now, rules=rules),
            first_time=not store.has_progress(session, person),
            counts=_count(cards, now, rules),
            new_cards_per_session=_new_cards(context, session, person),
        )


def overview(context: Context, person: UUID | None, *, now: datetime) -> Overview:
    """Where I am in each deck (D-102)."""
    if person is None:
        return Overview([], context.settings.new_cards_per_session)
    rules = _rules(context)
    with context.database.read() as session:
        decks = readable_decks(session, person)
        cards = _cards_in(session, person, decks)
        found = []
        for deck in decks:
            own = {key for key, deck_id in cards.decks.items() if deck_id == deck.id}
            part = _Cards(
                {key: deck.id for key in own},
                {key: progress for key, progress in cards.progress.items() if key in own},
                cards.failed & own,
                cards.suspended & own,
            )
            found.append(DeckProgress(deck.id, deck.name, len(own), _count(part, now, rules)))
        return Overview(found, _new_cards(context, session, person))


def set_new_cards_per_session(context: Context, person: UUID | None, count: int) -> None:
    if person is None:
        raise AccountRequired
    with context.database.write() as session:
        store.save_new_cards_per_session(session, person, count)


def suspend_card(context: Context, person: UUID | None, card_id: UUID, *, now: datetime) -> None:
    """For oneself. Being able to read the card is enough (D-50)."""
    with _own_view(context, person, card_id) as (session, me):
        store.suspend(session, me, card_id, now=now)


def resume_card(context: Context, person: UUID | None, card_id: UUID) -> None:
    with _own_view(context, person, card_id) as (session, me):
        store.resume(session, me, card_id)


def reset_card(context: Context, person: UUID | None, card_id: UUID) -> None:
    """The card is new again, for oneself only."""
    with _own_view(context, person, card_id) as (session, me):
        store.delete_progress(session, me, card_id)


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
        card, deck = _readable_card(session, person, card_id)
        found = store.find_progress(session, person, card_id)
        progress = found[0] if found else None
        if store.find_rating(session, person, rating_id) is None:
            progress = rate(progress, grade, now=now, rules=rules)
            store.add_rating(
                session, person, rating_id, card_id=card_id, grade=grade, after=progress, now=now
            )
        return _shown(card, deck.name, progress, now, rules)


def undo_rating(
    context: Context, person: UUID | None, rating_id: UUID, *, now: datetime
) -> ReviewCard:
    """Only the last rating of a card: the others are already counted in the next ones."""
    rules = _rules(context)
    with context.database.write() as session:
        rating = store.find_rating(session, person, rating_id) if person else None
        if rating is None:
            raise NotFound("rating_not_found")
        card, deck = _readable_card(session, person, rating.card_id)
        found = store.find_progress(session, person, card.id)
        if found is None or found[1] != rating_id:
            raise Refused("rating_not_last")
        store.take_back(session, rating)
        back = store.find_progress(session, person, card.id)
        return _shown(card, deck.name, back[0] if back else None, now, rules)


def _rules(context: Context) -> Rules:
    settings = context.settings
    return Rules(
        settings.day_start_hour_utc,
        settings.again_minutes,
        settings.fsrs_retention,
        settings.fragile_below,
    )


def _new_cards(context: Context, session: Session, person: UUID) -> int:
    chosen = store.find_new_cards_per_session(session, person)
    return chosen or context.settings.new_cards_per_session


def _cards_in(session: Session, person: UUID, decks: list[Deck]) -> _Cards:
    deck_ids = [deck.id for deck in decks]
    cards = deck_store.decks_of_cards(session, deck_ids)
    progress, failed = store.progress_in(session, person, deck_ids)
    suspended = store.suspended_in(session, person, deck_ids)
    return _Cards(
        cards,
        {key: progress.get(key) for key in cards if key not in suspended},
        failed,
        suspended,
    )


def _count(cards: _Cards, now: datetime, rules: Rules) -> Counts:
    counts = count(cards.progress, failed=cards.failed, now=now, rules=rules)
    return replace(counts, suspended=len(cards.suspended))


@contextmanager
def _own_view(
    context: Context, person: UUID | None, card_id: UUID
) -> Iterator[tuple[Session, UUID]]:
    """To change what only concerns this person, on a card that they can read."""
    with context.database.write() as session:
        _readable_card(session, person, card_id)
        yield session, person


def _readable_card(session: Session, person: UUID | None, card_id: UUID) -> tuple[Card, Deck]:
    card = deck_store.find_card(session, card_id)
    if card is None:
        raise NotFound("card_not_found")
    try:
        return card, readable_deck(session, person, card.deck_id)
    except NotFound:
        raise NotFound("card_not_found") from None


def _shown(
    card: Card, deck_name: str, progress: Progress | None, now: datetime, rules: Rules
) -> ReviewCard:
    return ReviewCard(
        card.id,
        deck_name,
        card.front,
        card.back,
        returns(progress, now=now, rules=rules),
        progress.again_at if progress else None,
    )
