"""Folders: labels that a person shared. They give access to what they hold (D-39, D-68 to
D-70)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.labels.names import key_of
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services import clock
from learning_app_api.services.access import (
    label_path,
    persons_on,
    reach_of,
    reached_card,
    reached_deck,
    reached_label,
)
from learning_app_api.services.context import Context, Forbidden, Refused
from learning_app_api.services.notifications import notify, opens
from learning_app_api.services.sharing import take_out_others, tell_lost
from learning_app_api.store import access as access_store
from learning_app_api.store import labels as store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck, Label


@dataclass(frozen=True)
class FolderSummary:
    id: UUID
    name: str
    # The pseudonym of who created it. None: the person who asks.
    creator: str | None
    right: Right
    item_count: int
    # How many others reach it.
    persons: int


def list_folders(context: Context, person: UUID | None) -> list[FolderSummary]:
    """Mine and those of others."""
    if person is None:
        return []
    with context.database.read() as session:
        reach = reach_of(session, person)
        labels = access_store.find_labels(session, list(reach.labels))
        counts = store.count_items(session, list(reach.labels))
        names = access_store.pseudonyms(session, {label.creator_id for label in labels})
        found = [
            FolderSummary(
                label.id,
                label.name,
                None if label.creator_id == person else names.get(label.creator_id),
                label_path(person, label, reach).right,
                counts.get(label.id, 0),
                len(persons_on(session, label).keys() - {person}),
            )
            for label in labels
            if label.kind == store.OBJECTS
        ]
        return sorted(found, key=lambda folder: (key_of(folder.name), folder.id))


def put_in(
    context: Context,
    person: UUID | None,
    label_id: UUID,
    *,
    deck_id: UUID | None = None,
    card_id: UUID | None = None,
    now: datetime,
) -> None:
    """This shares the object with everyone who reaches the folder: one must manage it."""
    with context.database.write() as session:
        label = _folder(session, person, label_id, Right.EDIT)
        found, _ = _object(session, person, deck_id, card_id, Right.MANAGE)
        if label.id in store.labels_on(session, found):
            return
        store.add_items(session, [(label, found)], person, now=now)
        if isinstance(found, Deck):
            followers = review_store.followers_of(session, label.id) - {person}
            notify(
                session,
                followers & persons_on(session, label).keys(),
                NotificationKind.FOLDER_DECK_ADDED,
                actor=person,
                target=opens(found),
                now=now,
                name=found.name,
                folder=label.name,
            )


def follow(
    context: Context, person: UUID | None, label_id: UUID, wanted: bool, *, now: datetime
) -> None:
    """The decks it holds, and those put there later, enter my reviews (D-94, CA-65)."""
    with context.database.write() as session:
        reached_label(session, person, label_id)
        review_store.choose_folder(session, person, label_id, wanted=wanted, now=now)


def take_out(
    context: Context,
    person: UUID | None,
    label_id: UUID,
    *,
    deck_id: UUID | None = None,
    card_id: UUID | None = None,
) -> None:
    """By whoever edits the folder, or manages the object, even without reaching the folder: its
    creator must be able to take back what someone else shared there (D-39, #44)."""
    with context.database.write() as session:
        found, right = _object(session, person, deck_id, card_id, Right.READ)
        folders = {folder.id for folder in access_store.folders_of(session, found, clock.now())}
        if right < Right.MANAGE or label_id not in folders:
            _, path = reached_label(session, person, label_id)
            if path.right < Right.EDIT and right < Right.MANAGE:
                raise Forbidden
        store.remove_items(session, [label_id], found)


def stop_sharing(context: Context, person: UUID | None, label_id: UUID, *, now: datetime) -> None:
    """It becomes a tag again: the others lose what it gave them, and what they had put in it
    goes out."""
    with context.database.write() as session:
        label, path = reached_label(session, person, label_id)
        if path.right < Right.CREATE:
            raise Forbidden
        tell_lost(session, label, person, now=now)
        access_store.remove_all_rights(session, label)
        take_out_others(session, label)


def is_folder(session: Session, label: Label) -> bool:
    return access_store.is_shared(session, label, clock.now())


def _folder(session: Session, person: UUID | None, label_id: UUID, at_least: Right) -> Label:
    label, _ = reached_label(session, person, label_id, at_least)
    if not is_folder(session, label):
        raise Refused("not_a_folder")
    return label


def _object(
    session: Session,
    person: UUID | None,
    deck_id: UUID | None,
    card_id: UUID | None,
    at_least: Right,
) -> tuple[Deck | Card, Right]:
    if deck_id:
        deck, path = reached_deck(session, person, deck_id, at_least)
        return deck, path.right
    card, _, path = reached_card(session, person, card_id, at_least)
    return card, path.right
