from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import FRONT, Faces, Kind, faces_of, parts_of
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.schedule import Grade, Progress, Rules, rate, returns
from learning_app_api.domain.review.session import Counts, Mode, count, next_return, select
from learning_app_api.services.access import (
    CardAlone,
    cards_alone,
    persons_on,
    reachable_decks,
    reached_label,
    readable_card,
    readable_deck,
    readable_decks_among,
)
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.decks import among_reviewed
from learning_app_api.services.labels import readable_items
from learning_app_api.services.notifications import named, notify, opens
from learning_app_api.store import decks as deck_store
from learning_app_api.store import review as store
from learning_app_api.store.tables import Card, Deck


@dataclass(frozen=True)
class ReviewCard:
    id: UUID
    part: str
    # None: a card shared alone, without its deck.
    deck_name: str | None
    faces: Faces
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
    """Without `id` nor `name`: the cards shared one by one."""

    id: UUID | None
    name: str | None
    card_count: int
    counts: Counts


@dataclass(frozen=True)
class Overview:
    decks: list[DeckProgress]
    new_cards_per_session: int


@dataclass(frozen=True)
class PersonCards:
    """The cards of some decks, as one person sees them."""

    # The name of the deck of each card, when the person can read it.
    names: dict[UUID, str | None]
    # Without the suspended cards: no mode offers them (D-58).
    progress: dict[store.Key, Progress | None]
    failed: set[store.Key]
    suspended: set[UUID]


def open_review(
    context: Context,
    person: UUID | None,
    deck_id: UUID | None,
    *,
    label_id: UUID | None = None,
    shared: bool = False,
    mode: Mode = Mode.DUE,
    size: int | None = None,
    now: datetime,
) -> Review:
    """The cards of one deck, of one label, those shared one by one, or all that I review."""
    with context.database.read() as session:
        if person is None and not (deck_id or label_id):
            return Review([], None, True, Counts(), context.settings.new_cards_per_session)
        decks: list[Deck] = []
        alone: list[CardAlone] = []
        if deck_id:
            decks = [readable_deck(session, person, deck_id)]
        elif label_id:
            decks, alone = readable_items(
                session, person, reached_label(session, person, label_id)[0]
            )
        elif shared:
            alone = [(card, None) for card in cards_alone(session, person)]
        else:
            decks, alone = _reviewed(session, person)
        cards = person_cards(session, person, decks, alone)
        offered = select(
            cards.progress, mode, failed=cards.failed, size=size, now=now, rules=rules_of(context)
        )
        return _opened(context, session, person, cards, offered, mode=mode, now=now)


def open_due(
    context: Context,
    session: Session,
    person: UUID,
    cards: PersonCards,
    *,
    size: int | None,
    now: datetime,
) -> Review:
    offered = select(
        cards.progress, Mode.DUE, failed=cards.failed, size=size, now=now, rules=rules_of(context)
    )
    return _opened(context, session, person, cards, offered, mode=Mode.DUE, now=now)


def open_cards(
    context: Context,
    session: Session,
    person: UUID,
    cards: PersonCards,
    offered: list[store.Key],
    *,
    next_return: tuple[int, int] | None,
    counts: Counts,
    now: datetime,
) -> Review:
    """These cards, in this order."""
    rules = rules_of(context)
    contents = deck_store.find_cards(session, list({card for card, _ in offered}))
    return Review(
        [
            _shown(
                contents[card],
                part,
                cards.names[card],
                cards.progress[card, part],
                now,
                rules,
            )
            for card, part in offered
        ],
        next_return,
        # The grades are only explained once.
        first_time=not store.has_progress(session, person),
        counts=counts,
        new_cards_per_session=_new_cards(context, session, person),
    )


def _opened(
    context: Context,
    session: Session,
    person: UUID,
    cards: PersonCards,
    offered: list[store.Key],
    *,
    mode: Mode,
    now: datetime,
) -> Review:
    rules = rules_of(context)
    review = open_cards(
        context,
        session,
        person,
        cards,
        offered,
        next_return=next_return(filter(None, cards.progress.values()), now=now, rules=rules),
        counts=_count(cards, now, rules),
        now=now,
    )
    if mode is not Mode.CRAM:
        return review
    # Cramming starts over: no card waits for later in the day (D-50).
    return replace(review, cards=[replace(card, again_at=None) for card in review.cards])


def overview(context: Context, person: UUID | None, *, now: datetime) -> Overview:
    """Where I am in each deck (D-102)."""
    if person is None:
        return Overview([], context.settings.new_cards_per_session)
    rules = rules_of(context)
    with context.database.read() as session:
        decks, alone = _reviewed(session, person)
        cards = person_cards(session, person, decks, alone)
        own_cards: dict[UUID | None, set[UUID]] = {deck.id: set() for deck in decks}
        if alone:
            own_cards[None] = {card.id for card, _ in alone}
        for card, deck_id, _ in deck_store.outlines(session, [deck.id for deck in decks], []):
            own_cards[deck_id].add(card)
        names = {deck.id: deck.name for deck in decks}
        found = []
        for deck_id, own in own_cards.items():
            part = PersonCards(
                cards.names,
                {key: progress for key, progress in cards.progress.items() if key[0] in own},
                cards.failed,
                cards.suspended & own,
            )
            counts = _count(part, now, rules)
            found.append(DeckProgress(deck_id, names.get(deck_id), len(own), counts))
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


def suspend_for_all(context: Context, person: UUID | None, card_id: UUID, *, now: datetime) -> None:
    """Nobody is offered the card any more. Everyone keeps their progress (D-59)."""
    with context.database.write() as session:
        card, deck = readable_card(session, person, card_id, Right.MANAGE)
        store.suspend_for_all(session, person, card_id, now=now)
        tell_reviewers(session, store.reviewers_of(session, card_id), card, deck, person, now=now)


def tell_reviewers(
    session: Session, persons: set[UUID], card: Card, deck: Deck, actor: UUID, *, now: datetime
) -> None:
    """Those who know the card, if they can still read it."""
    notify(
        session,
        persons & persons_on(session, card, deck).keys(),
        NotificationKind.CARD_SUSPENDED,
        actor=actor,
        target=opens(card),
        now=now,
        name=named(card),
    )


def resume_for_all(context: Context, person: UUID | None, card_id: UUID) -> None:
    with context.database.write() as session:
        readable_card(session, person, card_id, Right.MANAGE)
        store.resume_for_all(session, card_id)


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
    part: str = FRONT,
    grade: Grade,
    age: timedelta = timedelta(),
    now: datetime,
) -> ReviewCard:
    """Being able to read a card is enough to review it: the progress is one's own. `age`: how
    long ago it was graded, when it could not be sent at once (D-101)."""
    rules = rules_of(context)
    rated_at = now - age
    with context.database.write() as session:
        card, deck = readable_card(session, person, card_id)
        if part not in parts_of(Kind(card.kind), card.front):
            raise NotFound("card_not_found")
        key = card_id, part
        found = store.find_progress(session, person, key)
        progress = found[0] if found else None
        if store.find_rating(session, person, rating_id) is None:
            max_days = context.settings.offline_rating_max_days
            if age > timedelta(days=max_days):
                raise Refused("rating_too_old", limit=max_days)
            if card.meaning_changed_at and rated_at < card.meaning_changed_at:
                raise Refused("rating_outdated")
            progress = rate(progress, grade, now=rated_at, rules=rules)
            store.add_rating(
                session, person, rating_id, key=key, grade=grade, after=progress, now=rated_at
            )
        return _shown(card, part, _name_for(session, person, deck), progress, now, rules)


def forget_old_ratings(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        before = now - timedelta(days=context.settings.review_log_days)
        return store.forget_ratings(session, before)


def undo_rating(
    context: Context, person: UUID | None, rating_id: UUID, *, now: datetime
) -> ReviewCard:
    """Only the last rating of a card: the others are already counted in the next ones."""
    rules = rules_of(context)
    with context.database.write() as session:
        rating = store.find_rating(session, person, rating_id) if person else None
        if rating is None:
            raise NotFound("rating_not_found")
        card, deck = readable_card(session, person, rating.card_id)
        key = card.id, rating.part
        found = store.find_progress(session, person, key)
        if found is None or found[1] != rating_id:
            raise Refused("rating_not_last")
        store.take_back(session, rating)
        back = store.find_progress(session, person, key)
        shown = _name_for(session, person, deck)
        return _shown(card, key[1], shown, back[0] if back else None, now, rules)


def rules_of(context: Context) -> Rules:
    settings = context.settings
    return Rules(
        settings.day_start_hour_utc,
        settings.again_minutes,
        settings.fsrs_retention,
        settings.fragile_below,
    )


def _reviewed(session: Session, person: UUID) -> tuple[list[Deck], list[CardAlone]]:
    added = store.reviews_shared_cards(session, person)
    return (
        among_reviewed(session, person, reachable_decks(session, person)),
        [(card, None) for card in cards_alone(session, person)] if added else [],
    )


def _new_cards(context: Context, session: Session, person: UUID) -> int:
    chosen = store.find_new_cards_per_session(session, person)
    return chosen or context.settings.new_cards_per_session


def person_cards(
    session: Session, person: UUID, decks: list[Deck], alone: Iterable[CardAlone] = ()
) -> PersonCards:
    """These decks and these cards alone. A card reached both ways counts once (CA-95)."""
    alone = list(alone)
    deck_ids, card_ids = [deck.id for deck in decks], list({card.id for card, _ in alone})
    cards = deck_store.outlines(session, deck_ids, card_ids)
    progress, failed = store.progress_in(session, person, deck_ids, card_ids)
    suspended = {
        *store.suspended_in(session, person, deck_ids, card_ids),
        *store.suspended_for_all(session, deck_ids, card_ids),
    }
    names = {deck.id: deck.name for deck in [*decks, *(deck for _, deck in alone if deck)]}
    return PersonCards(
        {card: names.get(deck) for card, deck, _ in cards},
        {
            (card, part): progress.get((card, part))
            for card, _, parts in cards
            if card not in suspended
            for part in parts
        },
        failed,
        suspended,
    )


def _count(cards: PersonCards, now: datetime, rules: Rules) -> Counts:
    counts = count(cards.progress, failed=cards.failed, now=now, rules=rules)
    return replace(counts, suspended=len(cards.suspended))


@contextmanager
def _own_view(
    context: Context, person: UUID | None, card_id: UUID
) -> Iterator[tuple[Session, UUID]]:
    """To change what only concerns this person, on a card that they can read."""
    with context.database.write() as session:
        readable_card(session, person, card_id)
        yield session, person


def _name_for(session: Session, person: UUID, deck: Deck) -> str | None:
    """Nothing about a deck that the person cannot read."""
    return deck.name if readable_decks_among(session, person, [deck.id]) else None


def _shown(
    card: Card,
    part: str,
    deck_name: str | None,
    progress: Progress | None,
    now: datetime,
    rules: Rules,
) -> ReviewCard:
    return ReviewCard(
        card.id,
        part,
        deck_name,
        faces_of(deck_store.content_of(card), part),
        returns(progress, now=now, rules=rules),
        progress.again_at if progress else None,
    )
