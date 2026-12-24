"""Deleting a deck, now or later, and what each one keeps of it (D-56, D-84)."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import deck_path, persons_on, reach_of, readable_deck
from learning_app_api.services.context import Context, Forbidden
from learning_app_api.services.decks import DeckSummary, summaries
from learning_app_api.services.notifications import Opens, notify
from learning_app_api.store import access as access_store
from learning_app_api.store import decks as store
from learning_app_api.store.tables import Deck


@dataclass(frozen=True)
class Consequences:
    card_count: int
    # How many others reach the deck.
    persons: int
    # The others who added cards that are still there: pseudonym and number.
    contributors: dict[str, int]
    # How long the others can copy it, if it is deleted later.
    days: int


def consequences(context: Context, person: UUID | None, deck_id: UUID) -> Consequences:
    """What to know before deleting."""
    with context.database.read() as session:
        deck = _mine(session, person, deck_id)
        cards = store.cards_of(session, deck)
        counts = Counter(card.creator_id for card in cards if card.creator_id != person)
        names = access_store.pseudonyms(session, counts)
        return Consequences(
            len(cards),
            len(persons_on(session, deck).keys() - {person}),
            {names[who]: count for who, count in counts.most_common() if who in names},
            context.settings.deck_trash_days,
        )


def delete_later(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> None:
    """Until then it can be read, reviewed and copied, and nothing else."""
    days = context.settings.deck_trash_days
    with context.database.write() as session:
        deck = _mine(session, person, deck_id)
        if deck.erase_at is not None:
            return
        deck.erase_at = now + timedelta(days=days)
        _tell(session, deck, NotificationKind.DECK_DELETED_LATER, now=now, days=days)


def cancel(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> None:
    """Everyone's rights and progress never left."""
    with context.database.write() as session:
        deck = _mine(session, person, deck_id)
        if deck.kept:
            raise Forbidden
        if deck.erase_at is None:
            return
        deck.erase_at = None
        _tell(session, deck, NotificationKind.DECK_KEPT, now=now)


def delete_now(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> None:
    """Nobody reaches it any more. Whoever added or changed cards finds those in their trash."""
    days = context.settings.deck_trash_days
    with context.database.write() as session:
        deck = _mine(session, person, deck_id)
        others = persons_on(session, deck).keys() - {person}
        kept = _cards_to_keep(session, deck)
        erase_at = now + timedelta(days=days)
        for someone, contents in kept.items():
            own = store.add_deck(session, someone, deck.name, now=now)
            own.kept, own.erase_at = len(contents), erase_at
            store.add_cards(session, own, someone, contents, now=now)
            notify(
                session,
                [someone],
                NotificationKind.DECK_DELETED_CARDS_KEPT,
                actor=person,
                target=(Opens.DECK, own.id),
                now=now,
                name=deck.name,
                count=len(contents),
                days=days,
            )
        notify(
            session,
            others - kept.keys(),
            NotificationKind.DECK_DELETED,
            actor=person,
            now=now,
            name=deck.name,
        )
        store.delete(session, deck)


def list_trash(context: Context, person: UUID | None) -> list[DeckSummary]:
    """My decks that wait to be erased, and my cards from decks that others deleted."""
    if person is None:
        return []
    with context.database.read() as session:
        reach = reach_of(session, person)
        decks = store.deleted_by(session, person)
        found = {deck: path for deck in decks if (path := deck_path(person, deck, reach))}
        return summaries(session, person, found)


def erase_deleted_decks(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.erase_decks(session, now)


def _mine(session: Session, person: UUID | None, deck_id: UUID) -> Deck:
    """Only its creator deletes a deck (D-21)."""
    deck = readable_deck(session, person, deck_id)
    if deck.creator_id != person:
        raise Forbidden
    return deck


def _cards_to_keep(session: Session, deck: Deck) -> dict[UUID, list]:
    """For each other person, the cards they added, and those they changed and can still read."""
    cards = store.cards_of(session, deck)
    editors = store.editors_of(session, deck)
    readers = persons_on(session, deck).keys()
    kept: dict[UUID, list] = {}
    for card in cards:
        known = editors.get(card.id, set())
        if known - readers:
            known &= readers | persons_on(session, card, deck).keys()
        for person in {card.creator_id, *known} - {deck.creator_id}:
            kept.setdefault(person, []).append(store.content_of(card))
    return kept


def _tell(
    session: Session, deck: Deck, kind: NotificationKind, *, now: datetime, **params: int
) -> None:
    notify(
        session,
        persons_on(session, deck).keys(),
        kind,
        actor=deck.creator_id,
        target=(Opens.DECK, deck.id),
        now=now,
        name=deck.name,
        **params,
    )
