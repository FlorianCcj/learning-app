"""The same action on several cards of a deck (D-100). Each card keeps its own rules: those that
are refused are left as they are, with the reason."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.labels.names import key_of
from learning_app_api.services.access import readable_card, readable_deck
from learning_app_api.services.context import Context, NotFound, UseCaseError
from learning_app_api.services.decks import Resets, change_card, put_aside
from learning_app_api.services.labels import add_labels
from learning_app_api.store import decks as deck_store
from learning_app_api.store import review as review_store


@dataclass(frozen=True)
class Outcome:
    done: list[UUID]
    # The code of the refusal, and its limit, by card.
    refused: dict[UUID, tuple[str, int | None]]


@dataclass(frozen=True)
class Correction:
    id: UUID
    kind: Kind
    front: str
    back: str
    new_meaning: bool
    version: int | None


def count_reviewers(context: Context, person: UUID | None, card_ids: list[UUID]) -> int:
    """How many people would start over on at least one of these cards (D-104)."""
    with context.database.read() as session:
        for card_id in card_ids:
            readable_card(session, person, card_id, Right.EDIT)
        return review_store.count_reviewers(session, card_ids)


def correct(
    context: Context, person: UUID | None, corrections: list[Correction], *, now: datetime
) -> Outcome:
    by_id = {correction.id: correction for correction in corrections}
    resets = Resets()

    def change(session: Session, card_id: UUID) -> None:
        new = by_id[card_id]
        change_card(
            context,
            session,
            person,
            card_id,
            kind=new.kind,
            front=new.front,
            back=new.back,
            new_meaning=new.new_meaning,
            version=new.version,
            resets=resets,
            now=now,
        )

    return _each(
        context, by_id, change, after=lambda session: resets.tell(session, person, now=now)
    )


def delete(
    context: Context, person: UUID | None, card_ids: list[UUID], *, now: datetime
) -> Outcome:
    """Can be undone for a few seconds."""
    return _each(
        context, card_ids, lambda session, card_id: put_aside(session, person, card_id, now=now)
    )


def restore(
    context: Context, person: UUID | None, card_ids: list[UUID], *, now: datetime
) -> Outcome:
    """By whoever just deleted them, with everyone's progress."""
    since = _undo_since(context, now)

    def put_back(session: Session, card_id: UUID) -> None:
        if person is None or not deck_store.put_back(session, person, card_id, since):
            raise NotFound("card_not_found")

    return _each(context, card_ids, put_back)


def move(context: Context, person: UUID | None, card_ids: list[UUID], deck_id: UUID) -> Outcome:
    """Needs to manage both decks. A card keeps its creator and everyone's progress: those who
    reach both decks go on as before (D-100)."""
    with context.database.read() as session:
        readable_deck(session, person, deck_id, Right.MANAGE)

    def put_in(session: Session, card_id: UUID) -> None:
        card, deck = readable_card(session, person, card_id)
        readable_deck(session, person, deck.id, Right.MANAGE)
        card.deck_id = deck_id

    return _each(context, card_ids, put_in)


def suspend(
    context: Context, person: UUID | None, card_ids: list[UUID], *, now: datetime
) -> Outcome:
    """For oneself."""

    def set_aside(session: Session, card_id: UUID) -> None:
        readable_card(session, person, card_id)
        review_store.suspend(session, person, card_id, now=now)

    return _each(context, card_ids, set_aside)


def label(
    context: Context, person: UUID | None, card_ids: list[UUID], names: list[str], *, now: datetime
) -> Outcome:
    """Adds these labels; the ones already there stay."""
    names = list({key_of(name): name for name in names}.values())

    def put_on(session: Session, card_id: UUID) -> None:
        card, _ = readable_card(session, person, card_id)
        add_labels(context, session, person, card, names, now)

    return _each(context, card_ids, put_on)


def erase_deleted_cards(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return deck_store.erase_cards(session, _undo_since(context, now))


def _undo_since(context: Context, now: datetime) -> datetime:
    return now - timedelta(seconds=context.settings.card_undo_seconds + UNDO_LEEWAY_SECONDS)


# The time for the request to arrive: what the screen still offers must work.
UNDO_LEEWAY_SECONDS = 10


def _each(
    context: Context,
    card_ids: list[UUID] | dict,
    act: Callable[[Session, UUID], None],
    after: Callable[[Session], None] = lambda _: None,
) -> Outcome:
    done, refused = [], {}
    with context.database.write() as session:
        for card_id in dict.fromkeys(card_ids):
            try:
                act(session, card_id)
            except UseCaseError as refusal:
                refused[card_id] = refusal.code, refusal.limit
            else:
                done.append(card_id)
        after(session)
    return Outcome(done, refused)
