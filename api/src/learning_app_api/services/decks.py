from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right, effective_right
from learning_app_api.domain.cards.content import (
    Content,
    Faces,
    Kind,
    NoHole,
    clean_back,
    clean_front,
    faces_of,
    parts_of,
)
from learning_app_api.domain.cards.text import TextRefused, clean_line
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.sessions import open_guest_session
from learning_app_api.store import decks as store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck


@dataclass(frozen=True)
class DeckSummary:
    id: UUID
    name: str
    card_count: int


@dataclass(frozen=True)
class CardContent:
    id: UUID
    content: Content
    # For the person who asks: they set it aside; they already reviewed it.
    suspended: bool = False
    started: bool = False


@dataclass(frozen=True)
class CardToEdit:
    id: UUID
    deck_id: UUID
    content: Content
    # How many people would start over (D-104).
    reviewers: int


@dataclass(frozen=True)
class CreatedDeck:
    deck: DeckSummary
    # Set when this deck opened a session without an account: the browser must keep it.
    new_session: str | None


def create_deck(context: Context, person: UUID | None, name: str, *, now: datetime) -> CreatedDeck:
    """The first deck of a visitor opens their session: a simple visit writes nothing."""
    name = accepted(clean_line, "name", name, context.settings.deck_name_max_chars)
    token = None
    with context.database.write() as session:
        if person is None:
            person, token = open_guest_session(context, session, now=now)
        deck = store.add_deck(session, person, name, now=now)
        return CreatedDeck(DeckSummary(deck.id, deck.name, card_count=0), token)


def list_decks(context: Context, person: UUID | None) -> list[DeckSummary]:
    if person is None:
        return []
    with context.database.read() as session:
        decks = readable_decks(session, person)
        counts = store.count_cards(session, [deck.id for deck in decks])
        return [DeckSummary(deck.id, deck.name, counts.get(deck.id, 0)) for deck in decks]


def read_deck(context: Context, person: UUID | None, deck_id: UUID) -> DeckSummary:
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        count = store.count_cards(session, [deck.id]).get(deck.id, 0)
        return DeckSummary(deck.id, deck.name, count)


def list_cards(context: Context, person: UUID | None, deck_id: UUID) -> list[CardContent]:
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        progress, _ = review_store.progress_in(session, person, [deck.id], [])
        started = {card_id for card_id, _ in progress}
        suspended = review_store.suspended_in(session, person, [deck.id], [])
        return [
            CardContent(card.id, store.content_of(card), card.id in suspended, card.id in started)
            for card in store.cards_of(session, deck)
        ]


def add_card(
    context: Context,
    person: UUID | None,
    deck_id: UUID,
    *,
    kind: Kind = Kind.ONE_WAY,
    front: str,
    back: str,
    now: datetime,
) -> CardContent:
    with context.database.write() as session:
        deck = readable_deck(session, person, deck_id)
        content = accepted_content(context, kind, front, back)
        card = store.add_card(session, deck, person, content, now=now)
        return CardContent(card.id, content)


def preview_card(context: Context, kind: Kind, front: str, back: str) -> list[Faces]:
    """What the card will ask, before it is saved (D-49)."""
    content = accepted_content(context, kind, front, back)
    return [faces_of(content, part) for part in parts_of(content.kind, content.front)]


def read_card(context: Context, person: UUID | None, card_id: UUID) -> CardToEdit:
    with context.database.read() as session:
        card, _ = readable_card(session, person, card_id)
        reviewers = review_store.count_reviewers(session, card.id)
        return CardToEdit(card.id, card.deck_id, store.content_of(card), reviewers)


def edit_card(
    context: Context,
    person: UUID | None,
    card_id: UUID,
    *,
    kind: Kind,
    front: str,
    back: str,
    new_meaning: bool,
    now: datetime,
) -> None:
    """A new meaning makes everyone start over (D-51). A new kind always is one."""
    with context.database.write() as session:
        card, _ = readable_card(session, person, card_id)
        content = accepted_content(context, kind, front, back)
        before = store.content_of(card)
        if content == before:
            return
        if new_meaning or content.kind is not before.kind:
            review_store.delete_everyones_progress(session, card.id)
            card.meaning_changed_at = now
        card.kind, card.front, card.back = content.kind, content.front, content.back


def delete_card(context: Context, person: UUID | None, card_id: UUID) -> None:
    """By the creator of the card, or of its deck (D-21)."""
    with context.database.write() as session:
        card, deck = readable_card(session, person, card_id)
        if person not in (card.creator_id, deck.creator_id):
            raise Forbidden
        store.delete(session, card)


def delete_deck(context: Context, person: UUID | None, deck_id: UUID) -> None:
    """By its creator only (D-21)."""
    with context.database.write() as session:
        deck = readable_deck(session, person, deck_id)
        if deck.creator_id != person:
            raise Forbidden
        store.delete(session, deck)


def readable_decks(session: Session, person: UUID) -> list[Deck]:
    return [deck for deck in store.decks_within_reach(session, person) if _right(person, deck)]


def readable_decks_among(
    session: Session, person: UUID | None, deck_ids: Iterable[UUID]
) -> dict[UUID, Deck]:
    decks = store.find_decks(session, list(deck_ids))
    return {deck.id: deck for deck in decks if _right(person, deck)}


def readable_deck(session: Session, person: UUID | None, deck_id: UUID) -> Deck:
    """Same refusal for a deck that does not exist and for one that is not theirs, so that
    nobody learns which identifiers are in use."""
    deck = store.find_deck(session, deck_id)
    if deck is None or _right(person, deck) is None:
        raise NotFound("deck_not_found")
    return deck


def readable_card(session: Session, person: UUID | None, card_id: UUID) -> tuple[Card, Deck]:
    card = store.find_card(session, card_id)
    if card is None:
        raise NotFound("card_not_found")
    try:
        return card, readable_deck(session, person, card.deck_id)
    except NotFound:
        raise NotFound("card_not_found") from None


def _right(person: UUID | None, deck: Deck) -> Right | None:
    return effective_right(person, creator_id=deck.creator_id)


def accepted_content(context: Context, kind: Kind, front: str, back: str) -> Content:
    limit = context.settings.card_field_max_chars
    try:
        front = accepted(partial(clean_front, kind), "front", front, limit)
    except NoHole:
        raise Refused("front_without_hole") from None
    return Content(kind, front, accepted(partial(clean_back, kind), "back", back, limit))


def accepted(clean: Callable[..., str], field: str, text: str, limit: int) -> str:
    try:
        return clean(text, max_chars=limit)
    except TextRefused as refusal:
        too_long = refusal.problem is refusal.problem.TOO_LONG
        raise Refused(f"{field}_{refusal.problem}", limit=limit if too_long else None) from None
