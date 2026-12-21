"""Tags: labels that a person puts on decks and cards to sort them. Only they see them; being
able to read the object is enough (D-39, D-69)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.labels.names import clean_names, key_of
from learning_app_api.services.access import (
    CardAlone,
    reachable_decks,
    readable_card,
    readable_cards_among,
    readable_deck,
    readable_decks_among,
)
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.decks import DeckSummary, summaries
from learning_app_api.services.text import accepted
from learning_app_api.store import labels as store
from learning_app_api.store.tables import Card, Deck, Label


@dataclass(frozen=True)
class LabelSummary:
    id: UUID
    name: str
    item_count: int


@dataclass(frozen=True)
class LabelledCard:
    id: UUID
    # None: shared alone, without its deck.
    deck_name: str | None
    front: str


@dataclass(frozen=True)
class LabelContent:
    id: UUID
    name: str
    decks: list[DeckSummary]
    # The cards that carry the label themselves, whether or not their deck does.
    cards: list[LabelledCard]


def list_labels(context: Context, person: UUID | None) -> list[LabelSummary]:
    if person is None:
        return []
    with context.database.read() as session:
        labels = store.labels_of(session, person)
        counts = store.count_items(session, [label.id for label in labels])
        found = [LabelSummary(label.id, label.name, counts.get(label.id, 0)) for label in labels]
        return sorted(found, key=lambda label: key_of(label.name))


def read_label(context: Context, person: UUID | None, label_id: UUID) -> LabelContent:
    with context.database.read() as session:
        label = own_label(session, person, label_id)
        decks, cards = readable_items(session, person, label)
        reachable = reachable_decks(session, person)
        return LabelContent(
            label.id,
            label.name,
            summaries(session, person, {deck: reachable[deck] for deck in decks}),
            [LabelledCard(card.id, deck and deck.name, card.front) for card, deck in cards],
        )


def rename_label(context: Context, person: UUID | None, label_id: UUID, name: str) -> None:
    with context.database.write() as session:
        label = own_label(session, person, label_id)
        name = accepted(clean_line, "label", name, context.settings.label_name_max_chars)
        same = [other for other in store.labels_of(session, person) if other.id != label.id]
        if key_of(name) in {key_of(other.name) for other in same}:
            raise Refused("label_exists")
        label.name = name


def delete_label(context: Context, person: UUID | None, label_id: UUID) -> None:
    """The decks and the cards stay."""
    with context.database.write() as session:
        session.delete(own_label(session, person, label_id))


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
) -> tuple[list[LabelSummary], dict[UUID, list[str]]]:
    """My labels on a deck, and on each of its cards."""
    with context.database.read() as session:
        deck = readable_deck(session, person, deck_id)
        mine = {label.id: label.name for label in store.labels_of(session, person)}
        on_deck = store.labels_on(session, deck)
        return (
            [LabelSummary(key, name, 0) for key, name in mine.items() if key in on_deck],
            card_labels(session, person, [deck.id], []),
        )


def card_labels(
    session: Session, person: UUID, deck_ids: list[UUID], card_ids: list[UUID]
) -> dict[UUID, list[str]]:
    """My labels on the cards of these decks, and on these cards."""
    found: dict[UUID, list[str]] = {}
    for card, name in store.labels_by_card(session, person, deck_ids, card_ids):
        found.setdefault(card, []).append(name)
    return found


def own_label(session: Session, person: UUID | None, label_id: UUID) -> Label:
    label = store.find_label(session, label_id)
    if label is None or person is None or label.creator_id != person or label.kind != store.OBJECTS:
        raise NotFound("label_not_found")
    return label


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
    wanted = {
        label.id: label for label in store.labels_named(session, person, names, now=now).values()
    }
    mine = {label.id for label in store.labels_of(session, person)}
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
    labels = store.labels_named(session, person, _accepted_names(context, names), now=now)
    current = store.labels_on(session, found)
    new = [(label, found) for label in labels.values() if label.id not in current]
    store.add_items(session, new, person, now=now)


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
    names = {key: name for _, own in by_card for key, name in own.items()}
    labels = store.labels_named(session, person, names.values(), now=now)
    items = ((labels[key], card) for card, own in by_card for key in own)
    store.add_items(session, items, person, now=now)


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
