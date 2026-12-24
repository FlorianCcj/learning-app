"""Brings the cards of a file into a deck. The file is read at once and never kept (D-125):
what was read waits as a draft until the person confirms."""

import time
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.imports.anki import AnkiRefused, read_anki
from learning_app_api.domain.imports.encoding import UnknownEncoding, decode
from learning_app_api.domain.imports.markdown import read_markdown
from learning_app_api.domain.imports.reading import (
    REFUSALS,
    ImportedCard,
    Limits,
    Note,
    Reading,
    Reason,
    deck_name_from,
    without_duplicates,
)
from learning_app_api.domain.imports.table import is_separator, read_table
from learning_app_api.domain.labels.names import clean_names, key_of
from learning_app_api.services.access import readable_deck
from learning_app_api.services.accounts import check_room
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.labels import (
    accepted_public_tags,
    check_put,
    folder_names,
    label_cards,
    set_labels,
)
from learning_app_api.services.sessions import open_guest_session
from learning_app_api.services.text import accepted
from learning_app_api.store import decks as deck_store
from learning_app_api.store import imports as store
from learning_app_api.store import labels as label_store
from learning_app_api.store.anki_package import open_collection
from learning_app_api.store.tables import Deck, ImportDraft

TABLES = {"csv", "tsv", "txt"}  # Anki exports its text files as .txt
MARKDOWN = {"md", "markdown"}
FIRST_CARDS = 5
# Already cut to the limit when the file was read.
MANY = 1_000_000
BYTES_PER_MB = 1_000_000


@dataclass(frozen=True)
class ImportedLabels:
    """What the person chose, starting from what the file says."""

    # Only for a new deck: an existing one keeps its own.
    deck: list[str] = field(default_factory=list)
    public_tags: list[str] = field(default_factory=list)
    all_cards: list[str] = field(default_factory=list)
    each_card: bool = True


@dataclass(frozen=True)
class Preview:
    id: UUID
    deck_name: str
    separator: str | None
    # The file was not in UTF-8: the accents are to be checked.
    converted: bool
    to_create: int
    duplicates: int
    first_cards: list[ImportedCard]
    labels: ImportedLabels
    # The labels that cards carry one by one.
    card_labels: list[str]
    notes: list[Note]


NO_LABELS = ImportedLabels()


@dataclass(frozen=True)
class StartedImport:
    preview: Preview
    # Set when this import opened a session without an account: the browser must keep it.
    new_session: str | None


@dataclass(frozen=True)
class Report:
    deck_id: UUID
    deck_name: str
    card_count: int
    created: int
    notes: list[Note]


def start_import(
    context: Context,
    person: UUID | None,
    content: bytes,
    *,
    file_name: str,
    separator: str | None,
    deck_id: UUID | None,
    now: datetime,
) -> StartedImport:
    _may_import(context, person)
    if separator is not None and not is_separator(separator):
        raise Refused("separator_invalid")
    draft = _read(context, content, file_name, separator)
    token = None
    with context.database.write() as session:
        if person is None:
            person, token = open_guest_session(context, session, now=now)
        saved = store.replace_draft(session, person, draft, now=now)
        return StartedImport(_preview(session, person, saved, deck_id), token)


def preview_import(
    context: Context, person: UUID | None, import_id: UUID, *, deck_id: UUID | None, now: datetime
) -> Preview:
    with context.database.read() as session:
        draft = _draft(context, session, person, import_id, now=now)
        return _preview(session, person, draft, deck_id)


def confirm_import(
    context: Context,
    person: UUID | None,
    import_id: UUID,
    *,
    deck_id: UUID | None,
    deck_name: str | None,
    keep_duplicates: bool,
    labels: ImportedLabels = NO_LABELS,
    now: datetime,
) -> Report:
    """Into a deck that exists, or into a new one. Confirming twice imports once."""
    with context.database.write() as session:
        draft = _draft(context, session, person, import_id, now=now)
        if draft.report is not None:
            return _report(draft.report)
        if deck_id:
            deck = readable_deck(session, person, deck_id, Right.EDIT)
        else:
            limit = context.settings.deck_name_max_chars
            name = accepted(clean_line, "name", deck_name or "", limit)
            deck = deck_store.add_deck(session, person, name, now=now)
        existing = _faces(session, deck) if deck_id else []
        cards, notes = _sorted_out(draft, existing, keep_duplicates, into_existing=bool(deck_id))
        if not cards:
            raise Refused("import_empty")
        check_room(context, session, person, len(cards))
        if not labels.each_card:
            cards = [replace(card, labels=()) for card in cards]
        cards, labels, more = _without_folders(session, person, cards, labels)
        notes += more
        contents = [Content(Kind.ONE_WAY, card.front, card.back) for card in cards]
        added = deck_store.add_cards(session, deck, person, contents, now=now)
        by_card = [(found, card.labels) for found, card in zip(added, cards, strict=True)]
        label_cards(context, session, person, by_card, labels.all_cards, now=now)
        if not deck_id:
            set_labels(context, session, person, deck, labels.deck, now)
            label_store.replace_public_tags(
                session, deck, accepted_public_tags(context, labels.public_tags)
            )
        report = Report(
            deck.id,
            deck.name,
            deck_store.count_cards(session, [deck.id])[deck.id],
            len(cards),
            notes,
        )
        draft.report = asdict(report) | {"deck_id": str(deck.id)}
        draft.content = {}
        return report


@dataclass(frozen=True)
class AnkiDeck:
    id: UUID
    name: str
    created: int


@dataclass(frozen=True)
class AnkiReport:
    decks: list[AnkiDeck]
    notes: list[Note]
    new_session: str | None = None


def import_anki(
    context: Context, person: UUID | None, content: bytes, *, file_name: str, now: datetime
) -> AnkiReport:
    """One new deck per deck of the package that has cards (D-10), created at once: the
    destination is not a choice. With or without an account; the file is never kept (D-125)."""
    _may_import(context, person)
    if file_name.lower().endswith(".colpkg"):
        raise Refused("anki_collection_package")
    settings = context.settings
    deadline = time.monotonic() + settings.import_max_seconds
    try:
        package = open_collection(
            content,
            unpacked_max=settings.import_max_unpacked_mb * BYTES_PER_MB,
            max_seconds=settings.import_max_seconds,
            max_cards=settings.import_max_cards,
        )
        reading = read_anki(
            package, limits=_limits(context), out_of_time=lambda: time.monotonic() > deadline
        )
    except AnkiRefused as refused:
        limit = {
            "anki_too_slow": settings.import_max_seconds,
            "too_many_cards": settings.import_max_cards,
        }.get(refused.code, settings.import_max_unpacked_mb)
        raise Refused(refused.code, limit=limit) from None
    total = sum(len(cards) for cards in reading.decks.values())
    if total == 0:
        raise Refused("import_empty")
    if total > settings.import_max_cards:
        raise Refused("too_many_cards", limit=settings.import_max_cards)
    token = None
    with context.database.write() as session:
        if person is None:
            person, token = open_guest_session(context, session, now=now)
        check_room(context, session, person, total)
        names, _ = clean_names(
            (name for cards in reading.decks.values() for card in cards for name in card.labels),
            max_chars=MANY,
        )
        taken = {key_of(name) for name in folder_names(session, person, names)}
        notes = list(reading.notes) + [
            Note(Reason.LABEL_IS_FOLDER, 1, name) for name in names if key_of(name) in taken
        ]
        labels = {
            name: [tuple(n for n in card.labels if key_of(n) not in taken) for card in cards]
            for name, cards in reading.decks.items()
        }
        check_put(sum(len(own) for of_deck in labels.values() for own in of_deck))
        decks = []
        for name, cards in reading.decks.items():
            deck = deck_store.add_deck(session, person, name, now=now)
            added = deck_store.add_cards(
                session, deck, person, [card.content for card in cards], now=now
            )
            by_card = list(zip(added, labels[name], strict=True))
            label_cards(context, session, person, by_card, [], now=now)
            decks.append(AnkiDeck(deck.id, deck.name, len(cards)))
        return AnkiReport(decks, notes, token)


def _may_import(context: Context, person: UUID | None) -> None:
    """Before the file is read: reading it costs time (#26)."""
    if person is None and not context.settings.anonymous_enabled:
        raise AccountRequired


def delete_old_drafts(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.delete_drafts_before(session, _oldest(context, now))


def _oldest(context: Context, now: datetime) -> datetime:
    return now - timedelta(hours=context.settings.import_draft_hours)


def _draft(
    context: Context, session: Session, person: UUID | None, import_id: UUID, *, now: datetime
) -> ImportDraft:
    draft = store.find_draft(session, import_id)
    if draft is None or draft.user_id != person or draft.created_at < _oldest(context, now):
        raise NotFound("import_not_found")
    return draft


def _read(
    context: Context, content: bytes, file_name: str, separator: str | None
) -> dict[str, Any]:
    settings = context.settings
    limits = _limits(context)
    kind = file_name.rpartition(".")[2].lower()
    if kind not in TABLES | MARKDOWN:
        raise Refused("format_not_supported")
    try:
        text, converted = decode(content)
    except UnknownEncoding:
        raise Refused("encoding_unknown") from None
    reading = (
        read_markdown(text, limits=limits)
        if kind in MARKDOWN
        else read_table(text, limits=limits, separator=separator)
    )
    if len(reading.cards) > settings.import_max_cards:
        raise Refused("too_many_cards", limit=settings.import_max_cards)
    return _as_json(reading) | {
        "converted": converted,
        "proposed_name": reading.deck_name or deck_name_from(file_name, limits) or "",
    }


def _limits(context: Context) -> Limits:
    settings = context.settings
    return Limits(
        name_chars=settings.deck_name_max_chars,
        card_chars=settings.card_field_max_chars,
        label_chars=settings.label_name_max_chars,
        public_tags=settings.public_tags_max,
        public_tag_chars=settings.public_tag_max_chars,
    )


def _as_json(reading: Reading) -> dict[str, Any]:
    return {
        "separator": reading.separator,
        "deck_name": reading.deck_name,
        "cards": [[card.line, card.front, card.back, card.labels] for card in reading.cards],
        "labels": {
            "deck": reading.deck_labels,
            "public_tags": reading.public_tags,
            "all_cards": reading.labels,
        },
        "notes": [asdict(note) for note in reading.notes],
    }


def _preview(
    session: Session, person: UUID | None, draft: ImportDraft, deck_id: UUID | None
) -> Preview:
    if draft.report is not None:
        raise NotFound("import_not_found")
    existing = (
        _faces(session, readable_deck(session, person, deck_id, Right.EDIT)) if deck_id else []
    )
    cards, notes = _sorted_out(draft, existing, into_existing=bool(deck_id))
    labels = ImportedLabels(**draft.content["labels"])
    cards, labels, more = _without_folders(session, person, cards, labels)
    return Preview(
        id=draft.id,
        deck_name=draft.content["proposed_name"],
        separator=draft.content["separator"],
        converted=draft.content["converted"],
        to_create=len(cards),
        duplicates=sum(note.reason is Reason.DUPLICATE for note in notes),
        first_cards=cards[:FIRST_CARDS],
        labels=labels,
        card_labels=clean_names((label for card in cards for label in card.labels), max_chars=MANY)[
            0
        ],
        notes=notes + more,
    )


def _without_folders(
    session: Session, person: UUID | None, cards: list[ImportedCard], labels: ImportedLabels
) -> tuple[list[ImportedCard], ImportedLabels, list[Note]]:
    """A file sorts, it never shares (CA-106): the names of my folders are left out."""
    names, _ = clean_names(
        [*labels.deck, *labels.all_cards, *(name for card in cards for name in card.labels)],
        max_chars=MANY,
    )
    folders = folder_names(session, person, names)
    if not folders:
        return cards, labels, []
    taken = {key_of(name) for name in folders}

    def kept(names: Iterable[str]) -> list[str]:
        return [name for name in names if key_of(name) not in taken]

    return (
        [replace(card, labels=tuple(kept(card.labels))) for card in cards],
        replace(labels, deck=kept(labels.deck), all_cards=kept(labels.all_cards)),
        [Note(Reason.LABEL_IS_FOLDER, 1, name) for name in folders],
    )


def _sorted_out(
    draft: ImportDraft,
    existing: Iterable[tuple[str, str]],
    keep_duplicates: bool = False,
    *,
    into_existing: bool,
) -> tuple[list[ImportedCard], list[Note]]:
    content = draft.content
    cards = [
        ImportedCard(line, front, back, tuple(labels))
        for line, front, back, labels in content["cards"]
    ]
    notes = _notes(content["notes"])
    of_deck = [content["deck_name"], *content["labels"]["deck"], *content["labels"]["public_tags"]]
    if into_existing and any(of_deck):
        notes.append(Note(Reason.HEADER_NOT_APPLIED, 1, ", ".join(filter(None, of_deck))))
    if not keep_duplicates:
        cards, more = without_duplicates(cards, existing)
        notes += more
    # First what is missing from the deck, then what is only good to know.
    return cards, sorted(notes, key=lambda note: (note.reason not in REFUSALS, note.line))


def _faces(session: Session, deck: Deck) -> list[tuple[str, str]]:
    """Only what a file can bring: a card of another kind is never the same (D-76)."""
    contents = deck_store.contents_of(session, deck)
    return [(found.front, found.back) for found in contents if found.kind is Kind.ONE_WAY]


def _notes(saved: list[dict[str, Any]]) -> list[Note]:
    return [Note(Reason(note["reason"]), note["line"], note["text"]) for note in saved]


def _report(saved: dict[str, Any]) -> Report:
    return Report(**saved | {"deck_id": UUID(saved["deck_id"]), "notes": _notes(saved["notes"])})
