"""Tags: labels that a person puts on decks and cards to sort them. Only they see them; being
able to read the object is enough (D-39, D-69)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.labels.names import clean_names, key_of
from learning_app_api.services import clock
from learning_app_api.services.access import (
    CardAlone,
    persons_on,
    reach_of,
    reachable_decks,
    reached_card,
    reached_label,
    readable_card,
    readable_cards_among,
    readable_deck,
    readable_decks_among,
)
from learning_app_api.services.context import Context, Forbidden, Refused
from learning_app_api.services.decks import DeckSummary, summaries
from learning_app_api.services.sharing import accept_invitation, tell_lost
from learning_app_api.services.text import accepted
from learning_app_api.store import access as access_store
from learning_app_api.store import labels as store
from learning_app_api.store import review as review_store
from learning_app_api.store.tables import Card, Deck, Label

# Each one is a line to write, while nobody else can write (#50): a few seconds at this size.
MAX_PUT = 100_000


@dataclass(frozen=True)
class LabelSummary:
    id: UUID
    name: str
    item_count: int


@dataclass(frozen=True)
class FolderName:
    id: UUID
    name: str
    # The pseudonym of who created it. None: the person who asks.
    creator: str | None


@dataclass(frozen=True)
class LabelledCard:
    id: UUID
    # The person can put it in a folder.
    can_manage: bool
    # None: shared alone, without its deck.
    deck_name: str | None
    front: str


@dataclass(frozen=True)
class LabelContent:
    id: UUID
    name: str
    # The pseudonym of who created it. None: the person who asks.
    creator: str | None
    right: Right
    # A folder, and not a tag that only its creator sees.
    shared: bool
    # How many others reach it.
    persons: int
    # I follow it: what it holds is in my reviews.
    in_review: bool
    decks: list[DeckSummary]
    # The cards that carry the label themselves, whether or not their deck does.
    cards: list[LabelledCard]
    # In a folder, the pseudonym of who put each deck or card there. Without its creator.
    added_by: dict[UUID, str]


def list_labels(context: Context, person: UUID | None) -> list[LabelSummary]:
    """My tags. The folders are listed apart."""
    if person is None:
        return []
    with context.database.read() as session:
        labels = tags_of(session, person)
        counts = store.count_items(session, [label.id for label in labels])
        found = [LabelSummary(label.id, label.name, counts.get(label.id, 0)) for label in labels]
        return sorted(found, key=lambda label: key_of(label.name))


def read_label(
    context: Context, person: UUID | None, label_id: UUID, *, now: datetime
) -> LabelContent:
    """Opening a folder accepts the invitation to it."""
    with context.database.read() as session:
        label, path = reached_label(session, person, label_id)
        decks, cards = readable_items(session, person, label)
        reachable = reachable_decks(session, person)
        reach = reach_of(session, person)
        persons = persons_on(session, label).keys()
        added = {
            key: who
            for key, who in store.added_by(session, label.id).items()
            if who and who != label.creator_id
        }
        names = access_store.pseudonyms(session, {label.creator_id, *added.values()})
        found = LabelContent(
            label.id,
            label.name,
            None if label.creator_id == person else names.get(label.creator_id),
            path.right,
            access_store.is_shared(session, label, clock.now()),
            len(persons - {person}),
            review_store.follows(session, person, label.id),
            summaries(session, person, {deck: reachable[deck] for deck in decks}),
            [
                LabelledCard(
                    card.id,
                    reached_card(session, person, card.id)[2].right >= Right.MANAGE,
                    deck and deck.name,
                    card.front,
                )
                for card, deck in cards
            ],
            {key: names[who] for key, who in added.items() if who in names},
        )
        invited = label.id in reach.invited
    if invited:
        with context.database.write() as session:
            label, _ = reached_label(session, person, label_id)
            accept_invitation(session, person, label, now=now)
    return found


def rename_label(context: Context, person: UUID | None, label_id: UUID, name: str) -> None:
    with context.database.write() as session:
        label, path = reached_label(session, person, label_id)
        if path.right < Right.OWN:
            raise Forbidden
        name = accepted(clean_line, "label", name, context.settings.label_name_max_chars)
        same = [
            other for other in store.labels_of(session, label.creator_id) if other.id != label.id
        ]
        if key_of(name) in {key_of(other.name) for other in same}:
            raise Refused("label_exists")
        label.name = name


def delete_label(context: Context, person: UUID | None, label_id: UUID, *, now: datetime) -> None:
    """The decks and the cards stay. The others lose what a folder gave them."""
    with context.database.write() as session:
        label, path = reached_label(session, person, label_id)
        if path.right < Right.CREATE:
            raise Forbidden
        tell_lost(session, label, person, now=now)
        session.delete(label)


def label_deck(
    context: Context, person: UUID | None, deck_id: UUID, names: list[str], *, now: datetime
) -> None:
    with context.database.write() as session:
        deck = readable_deck(session, person, deck_id)
        set_labels(context, session, person, deck, names, now)


def label_card(
    context: Context, person: UUID | None, card_id: UUID, names: list[str], *, now: datetime
) -> None:
    with context.database.write() as session:
        card, _ = readable_card(session, person, card_id)
        set_labels(context, session, person, card, names, now)


def deck_labels(
    context: Context, person: UUID | None, deck_id: UUID
) -> tuple[list[LabelSummary], dict[UUID, list[str]], list[FolderName]]:
    """My tags on a deck, and on each of its cards; then the folders that hold the deck, among
    those that I reach."""
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        mine = {label.id: label.name for label in tags_of(session, person)}
        on_deck = store.labels_on(session, deck)
        return (
            [LabelSummary(key, name, 0) for key, name in mine.items() if key in on_deck],
            card_labels(session, person, [deck.id], []),
            _folders_among(session, person, on_deck),
        )


def _folders_among(session: Session, person: UUID, label_ids: set[UUID]) -> list[FolderName]:
    found = access_store.find_labels(
        session, list(label_ids & reach_of(session, person).labels.keys())
    )
    names = access_store.pseudonyms(session, {folder.creator_id for folder in found})
    return [
        FolderName(
            folder.id,
            folder.name,
            None if folder.creator_id == person else names.get(folder.creator_id),
        )
        for folder in sorted(found, key=lambda folder: key_of(folder.name))
    ]


def card_labels(
    session: Session, person: UUID, deck_ids: list[UUID], card_ids: list[UUID]
) -> dict[UUID, list[str]]:
    """My labels on the cards of these decks, and on these cards."""
    found: dict[UUID, list[str]] = {}
    shared = access_store.shared_labels_of(session, person, clock.now())
    for card, label, name in store.labels_by_card(session, person, deck_ids, card_ids):
        if label not in shared:
            found.setdefault(card, []).append(name)
    return found


def tags_of(session: Session, person: UUID) -> list[Label]:
    """My labels that nobody else sees."""
    shared = access_store.shared_labels_of(session, person, clock.now())
    return [label for label in store.labels_of(session, person) if label.id not in shared]


def _folder_names(session: Session, person: UUID, tags: list[Label]) -> set[str]:
    """The names that a tag cannot have: those of my folders."""
    ids = {tag.id for tag in tags}
    return {key_of(label.name) for label in store.labels_of(session, person) if label.id not in ids}


def _tags_named(
    session: Session, person: UUID, names: list[str], *, now: datetime
) -> dict[str, Label]:
    """Putting something in a folder shares it: that is never done by giving a name."""
    tags = tags_of(session, person)
    if {key_of(name) for name in names} & _folder_names(session, person, tags):
        raise Refused("label_is_folder")
    return store.labels_named(session, person, tags, names, now=now)


def readable_items(
    session: Session, person: UUID, label: Label
) -> tuple[list[Deck], list[CardAlone]]:
    """What carries the label, without what the person can no longer read."""
    deck_ids, card_ids = store.items_of(session, label.id)
    decks = readable_decks_among(session, person, deck_ids)
    return (
        [decks[key] for key in deck_ids if key in decks],
        readable_cards_among(session, person, card_ids),
    )


def set_labels(
    context: Context,
    session: Session,
    person: UUID | None,
    found: Deck | Card,
    names: Iterable[str],
    now: datetime,
) -> None:
    """These names and no others."""
    names = _accepted_names(context, names)
    wanted = {label.id: label for label in _tags_named(session, person, names, now=now).values()}
    mine = {label.id for label in tags_of(session, person)}
    current = store.labels_on(session, found) & mine
    store.remove_items(session, current - wanted.keys(), found)
    new = [(label, found) for key, label in wanted.items() if key not in current]
    store.add_items(session, new, person, now=now)


def add_labels(
    context: Context,
    session: Session,
    person: UUID | None,
    found: Deck | Card,
    names: Iterable[str],
    now: datetime,
) -> None:
    """These names too."""
    labels = _tags_named(session, person, _accepted_names(context, names), now=now)
    current = store.labels_on(session, found)
    new = [(label, found) for label in labels.values() if label.id not in current]
    store.add_items(session, new, person, now=now)


def check_put(count: int) -> None:
    """For all that one transaction puts, whatever the number of decks (#50)."""
    if count > MAX_PUT:
        raise Refused("too_many_labels", limit=MAX_PUT)


def label_cards(
    context: Context,
    session: Session,
    person: UUID,
    cards: Iterable[tuple[Card, Iterable[str]]],
    for_all: Iterable[str],
    *,
    now: datetime,
) -> None:
    """For cards just created, so without any label yet: each one's own, and those for all."""
    for_all = _accepted_names(context, for_all)
    by_card = [(card, {key_of(name): name for name in [*own, *for_all]}) for card, own in cards]
    check_put(sum(len(own) for _, own in by_card))
    names = {key: name for _, own in by_card for key, name in own.items()}
    labels = _tags_named(session, person, list(names.values()), now=now)
    items = ((labels[key], card) for card, own in by_card for key in own)
    store.add_items(session, items, person, now=now)


def folder_names(session: Session, person: UUID | None, names: Iterable[str]) -> list[str]:
    """Among these names, those of my folders: a file never puts anything there (D-133)."""
    if person is None:
        return []
    taken = _folder_names(session, person, tags_of(session, person))
    return [name for name in names if key_of(name) in taken]


def accepted_public_tags(context: Context, names: Iterable[str]) -> list[str]:
    settings = context.settings
    kept, too_long = clean_names(names, max_chars=settings.public_tag_max_chars)
    if too_long:
        raise Refused("public_tag_too_long", limit=settings.public_tag_max_chars)
    if len(kept) > settings.public_tags_max:
        raise Refused("too_many_public_tags", limit=settings.public_tags_max)
    return kept


def _accepted_names(context: Context, names: Iterable[str]) -> list[str]:
    limit = context.settings.label_name_max_chars
    kept, too_long = clean_names(names, max_chars=limit)
    if too_long:
        raise Refused("label_too_long", limit=limit)
    return kept
