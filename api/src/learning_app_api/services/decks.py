from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import partial
from math import ceil
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Path, Right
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
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.day import review_day
from learning_app_api.services import clock
from learning_app_api.services.access import (
    card_path,
    persons_on,
    reach_of,
    reachable_decks,
    reached_deck,
    readable_card,
    readable_deck,
    readable_decks_among,
    readable_labels_among,
)
from learning_app_api.services.accounts import check_room
from learning_app_api.services.context import Conflict, Context, Forbidden, Refused
from learning_app_api.services.notifications import Opens, notify
from learning_app_api.services.sessions import open_guest_session
from learning_app_api.services.sharing import accept_invitation
from learning_app_api.services.text import accepted
from learning_app_api.store import access as access_store
from learning_app_api.store import decks as store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck


@dataclass(frozen=True)
class DeckSummary:
    id: UUID
    name: str
    card_count: int
    right: Right
    # The pseudonym of who created it. None: the person who asks.
    creator: str | None
    in_review: bool
    # Someone else has a right on it, or will have one.
    shared: bool
    copied_from: str | None = None
    # Deleted: how many days are left before it is erased.
    erased_in_days: int | None = None
    # Only my cards, from a deck that someone else deleted.
    kept: bool = False


@dataclass(frozen=True)
class CardContent:
    id: UUID
    content: Content
    can_edit: bool = True
    can_delete: bool = True
    can_manage: bool = True
    # The name of the deck it was copied from, empty if it could not be seen.
    copied_from: str | None = None
    # For the person who asks: they set it aside; they already reviewed it.
    suspended: bool = False
    started: bool = False
    version: int = 1
    # Some of it is to review today.
    due: bool = False
    # For everyone, and the pseudonym of who did it when they have one.
    suspended_for_all: bool = False
    suspended_by: str | None = None


@dataclass(frozen=True)
class CardToEdit:
    id: UUID
    deck_id: UUID
    # None: the person cannot read the deck.
    deck_name: str | None
    content: Content
    # How many people would start over (D-104).
    reviewers: int
    version: int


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
        return CreatedDeck(
            DeckSummary(deck.id, deck.name, 0, Right.CREATE, None, in_review=True, shared=False),
            token,
        )


def list_decks(context: Context, person: UUID | None) -> list[DeckSummary]:
    with context.database.read() as session:
        return summaries(session, person, reachable_decks(session, person))


def read_deck(
    context: Context, person: UUID | None, deck_id: UUID, *, now: datetime
) -> DeckSummary:
    """Opening a deck accepts the invitation to it, if that is how the person got it."""
    with context.database.read() as session:
        deck, path = reached_deck(session, person, deck_id)
        invited = deck.id in reach_of(session, person).invited
        found = summaries(session, person, {deck: path})[0]
    if invited:
        with context.database.write() as session:
            deck, _ = reached_deck(session, person, deck_id)
            accept_invitation(session, person, deck, now=now)
    return found


def summaries(
    session: Session, person: UUID | None, decks: Mapping[Deck, Path]
) -> list[DeckSummary]:
    if person is None:
        return []
    counts = store.count_cards(session, [deck.id for deck in decks])
    names = access_store.pseudonyms(session, {deck.creator_id for deck in decks})
    shared = access_store.shared_among(session, [deck.id for deck in decks], clock.now())
    in_review = {deck.id for deck in among_reviewed(session, person, decks)}
    return [
        DeckSummary(
            deck.id,
            deck.name,
            counts.get(deck.id, 0),
            path.right,
            None if deck.creator_id == person else names.get(deck.creator_id),
            deck.id in in_review,
            deck.id in shared,
            deck.copied_from,
            _days_left(deck),
            bool(deck.kept),
        )
        for deck, path in decks.items()
    ]


def _days_left(deck: Deck) -> int | None:
    left = deck.erase_at and deck.erase_at - clock.now()
    return left and ceil(left / timedelta(days=1))


def among_reviewed(session: Session, person: UUID, decks: Iterable[Deck]) -> list[Deck]:
    """Those that the person reviews: their own, the ones they added, and those in a folder they
    follow and still reach (D-50, D-94)."""
    added, excluded = review_store.chosen_decks(session, person)
    in_folders = review_store.decks_in_followed_folders(session, person)
    folders = readable_labels_among(
        session, person, {label for labels in in_folders.values() for label in labels}
    )
    added |= {deck for deck, labels in in_folders.items() if labels & folders.keys()}
    return [
        deck
        for deck in decks
        if deck.id not in excluded and (deck.creator_id == person or deck.id in added)
    ]


def choose_for_review(
    context: Context, person: UUID | None, deck_id: UUID, wanted: bool, *, now: datetime
) -> None:
    """Being able to read a deck is enough to add it to one's reviews, or to take it out."""
    with context.database.write() as session:
        deck = readable_deck(session, person, deck_id)
        review_store.choose_deck(
            session, person, deck, wanted=wanted, own=deck.creator_id == person, now=now
        )


def list_cards(context: Context, person: UUID | None, deck_id: UUID) -> list[CardContent]:
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        return card_contents(context, session, person, [deck.id], store.cards_of(session, deck))


def card_contents(
    context: Context, session: Session, person: UUID, deck_ids: list[UUID], cards: list[Card]
) -> list[CardContent]:
    """These cards as this person sees them. `deck_ids`: when they are all those of some decks."""
    scope = deck_ids, [] if deck_ids else [card.id for card in cards]
    reach = reach_of(session, person)
    decks = {deck.id: deck for deck in store.find_decks(session, list({c.deck_id for c in cards}))}
    progress, _ = review_store.progress_in(session, person, *scope)
    started = {card_id for card_id, _ in progress}
    today = review_day(clock.now(), context.settings.day_start_hour_utc)
    due = {card_id for (card_id, _), known in progress.items() if known.due_on <= today}
    suspended = review_store.suspended_in(session, person, *scope)
    for_all = review_store.suspended_for_all(session, *scope)
    names = access_store.pseudonyms(session, set(filter(None, for_all.values())))
    found = []
    for card in cards:
        deck = decks[card.deck_id]
        right = card_path(person, card, deck, reach).right
        found.append(
            CardContent(
                card.id,
                store.content_of(card),
                can_edit=right >= Right.EDIT,
                can_delete=right >= Right.EDIT and person in (card.creator_id, deck.creator_id),
                can_manage=right >= Right.MANAGE,
                copied_from=card.copied_from,
                suspended=card.id in suspended,
                started=card.id in started,
                due=card.id in due,
                version=card.version,
                suspended_for_all=card.id in for_all,
                suspended_by=names.get(for_all.get(card.id)),
            )
        )
    return found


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
        deck = readable_deck(session, person, deck_id, Right.EDIT)
        content = accepted_content(context, kind, front, back)
        check_room(context, session, person, 1)
        card = store.add_card(session, deck, person, content, now=now)
        return CardContent(card.id, content)


def preview_card(context: Context, kind: Kind, front: str, back: str) -> list[Faces]:
    """What the card will ask, before it is saved (D-49)."""
    content = accepted_content(context, kind, front, back)
    return [faces_of(content, part) for part in parts_of(content.kind, content.front)]


def read_card(context: Context, person: UUID | None, card_id: UUID) -> CardToEdit:
    with context.database.read() as session:
        card, deck = readable_card(session, person, card_id)
        shown = deck.id in readable_decks_among(session, person, [deck.id])
        reviewers = review_store.count_reviewers(session, [card.id])
        return CardToEdit(
            card.id,
            deck.id,
            deck.name if shown else None,
            store.content_of(card),
            reviewers,
            card.version,
        )


def edit_card(
    context: Context,
    person: UUID | None,
    card_id: UUID,
    *,
    kind: Kind,
    front: str,
    back: str,
    new_meaning: bool,
    version: int | None = None,
    now: datetime,
) -> None:
    with context.database.write() as session:
        resets = Resets()
        change_card(
            context,
            session,
            person,
            card_id,
            kind=kind,
            front=front,
            back=back,
            new_meaning=new_meaning,
            version=version,
            resets=resets,
            now=now,
        )
        resets.tell(session, person, now=now)


class Resets:
    """Who starts over on which cards: one message per person and per deck, not one per card."""

    def __init__(self) -> None:
        self._found: dict[UUID, tuple[Deck, Counter[UUID]]] = {}

    def add(self, session: Session, card: Card, deck: Deck) -> None:
        known = review_store.reviewers_of(session, card.id)
        if known:
            _, counts = self._found.setdefault(deck.id, (deck, Counter()))
            counts.update(known & persons_on(session, card, deck).keys())

    def tell(self, session: Session, actor: UUID | None, *, now: datetime) -> None:
        for deck, counts in self._found.values():
            readable = persons_on(session, deck).keys()
            for person, count in counts.items():
                # The name of the deck only for those who can read it.
                shown = {"name": deck.name} if person in readable else {}
                notify(
                    session,
                    [person],
                    NotificationKind.CARDS_RESET,
                    actor=actor,
                    target=(Opens.DECK, deck.id),
                    now=now,
                    count=count,
                    **shown,
                )


def change_card(
    context: Context,
    session: Session,
    person: UUID | None,
    card_id: UUID,
    *,
    kind: Kind,
    front: str,
    back: str,
    new_meaning: bool,
    version: int | None,
    resets: Resets,
    now: datetime,
) -> None:
    """A new meaning makes everyone start over (D-51). A new kind always is one. `version`: the
    one that the person saw; refused if someone changed the card since."""
    card, deck = readable_card(session, person, card_id, Right.EDIT)
    content = accepted_content(context, kind, front, back)
    before = store.content_of(card)
    if content == before:
        return
    if version is not None and version != card.version:
        raise Conflict("card_changed")
    if new_meaning or content.kind is not before.kind:
        resets.add(session, card, deck)
        review_store.delete_everyones_progress(session, card.id)
        card.meaning_changed_at = now
    card.kind, card.front, card.back = content.kind, content.front, content.back
    card.version += 1
    if card.creator_id != person:
        store.add_editor(session, card.id, person, now=now)


def delete_card(context: Context, person: UUID | None, card_id: UUID, *, now: datetime) -> None:
    with context.database.write() as session:
        put_aside(session, person, card_id, now=now)


def put_aside(session: Session, person: UUID | None, card_id: UUID, *, now: datetime) -> None:
    """By the creator of the card, or of its deck (D-21). It can come back for a few seconds."""
    card, deck = readable_card(session, person, card_id)
    if person not in (card.creator_id, deck.creator_id):
        raise Forbidden("card_of_someone_else")
    if deck.erase_at:
        raise Forbidden("deck_being_deleted")
    store.put_aside(session, card, person, now=now)


def accepted_content(context: Context, kind: Kind, front: str, back: str) -> Content:
    limit = context.settings.card_field_max_chars
    try:
        front = accepted(partial(clean_front, kind), "front", front, limit)
    except NoHole:
        raise Refused("front_without_hole") from None
    return Content(kind, front, accepted(partial(clean_back, kind), "back", back, limit))
