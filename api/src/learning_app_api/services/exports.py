"""Taking one's work away (D-25): all one's data in JSON (CA-52), or one deck for Anki
(CA-53). Made at once and never kept (D-142). Never a personal detail of someone else (CA-39):
no pseudonym, no name, no address but mine."""

import json
import secrets
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from learning_app_api.domain.cards.content import Content, Kind
from learning_app_api.domain.exports.anki import ExportedCard, build_anki
from learning_app_api.services.access import readable_deck, require_account
from learning_app_api.services.context import Context
from learning_app_api.store import accounts as account_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import exports as store
from learning_app_api.store import labels as label_store
from learning_app_api.store import reports as report_store
from learning_app_api.store.anki_package import write_package

FORMAT = "learning-app-export"
VERSION = 1


@dataclass(frozen=True)
class AnkiFile:
    name: str
    content: bytes


def export_my_data(context: Context, person: UUID | None, *, now: datetime) -> Iterator[str]:
    """In pieces, so that a big file is sent as it is written. Refused before the first one."""
    with context.database.read() as session:
        me = require_account(session, person)
    return _pieces(context, me.id, now)


def _pieces(context: Context, person: UUID, now: datetime) -> Iterator[str]:
    """Read in one transaction."""
    with context.database.read() as session:
        me = account_store.find_person(session, person)
        if me is None:  # Left between the check and the first piece.
            return
        decks = store.decks_created_by(session, me.id)
        cards = store.cards_in(session, [deck.id for deck in decks])
        on_decks, on_cards = defaultdict(list), defaultdict(list)
        for name, deck_id, card_id in store.my_label_items(session, me.id):
            (on_decks[deck_id] if deck_id else on_cards[card_id]).append(name)
        by_deck = defaultdict(list)
        for card in cards:
            by_deck[card.deck_id].append(card)
        head = {
            "format": FORMAT,
            "version": VERSION,
            "exported_at": now.isoformat(),
            "account": {
                "kind": me.kind,
                "pseudonym": me.pseudonym,
                "email": me.email,
                "first_name": me.first_name,
                "last_name": me.last_name,
                "created_at": me.created_at.isoformat(),
            },
            "labels": [
                {"name": label.name, "kind": label.kind}
                for label in store.my_labels(session, me.id)
            ],
            "groups": store.my_groups(session, me.id),
        }
        yield json.dumps(head, ensure_ascii=False)[:-1] + ', "decks": ['
        for number, deck in enumerate(decks):
            entry = {
                "id": str(deck.id),
                "name": deck.name,
                "created_at": deck.created_at.isoformat(),
                "copied_from": deck.copied_from,
                "in_trash": deck.erase_at is not None,
                "labels": sorted(on_decks[deck.id]),
                "public_tags": label_store.public_tags_of(session, deck),
                "cards": [_card(card, on_cards[card.id]) for card in by_deck[deck.id]],
            }
            yield ("," if number else "") + json.dumps(entry, ensure_ascii=False)
        progress = [
            {
                "card_id": str(found.card_id),
                "deck": deck_name,
                "part": found.part,
                "stability": found.stability,
                "difficulty": found.difficulty,
                "reviewed_on": found.reviewed_on.isoformat(),
                "due_on": found.due_on.isoformat(),
            }
            for found, deck_name in store.my_progress(session, me.id)
        ]
        ratings = [
            {
                "card_id": str(rating.card_id),
                "part": rating.part,
                "grade": rating.grade,
                "rated_at": rating.rated_at.isoformat(),
            }
            for rating in store.my_ratings(session, me.id)
        ]
        reports = [
            {
                "deck": report.deck_name,
                "category": report.category,
                "text": report.text,
                "state": report.state,
                "decision": report.decision,
                "created_at": report.created_at.isoformat(),
                "comments": [
                    {"by_admin": comment.by_admin, "text": comment.text}
                    for comment in report_store.comments_on(session, report.id)
                ],
            }
            for report in store.my_reports(session, me.id)
        ]
        tail = {"progress": progress, "ratings": ratings, "reports": reports}
        yield "]," + json.dumps(tail, ensure_ascii=False)[1:]


def export_deck_to_anki(
    context: Context, person: UUID | None, deck_id: UUID, *, now: datetime
) -> AnkiFile:
    """A deck I can read, with my own labels as tags; never the progress (D-25). As a copy,
    it needs an account (CA-68)."""
    with context.database.read() as session:
        me = require_account(session, person)
        deck = readable_deck(session, me.id, deck_id)
        contents = deck_store.cards_of(session, deck)
        mine: dict[UUID, list[str]] = defaultdict(list)
        for name, _, card_id in store.my_label_items(session, me.id):
            if card_id:
                mine[card_id].append(name)
        cards = [
            ExportedCard(
                Content(Kind(card.kind), card.front, card.back), tuple(sorted(mine[card.id]))
            )
            for card in contents
        ]
        export = build_anki(
            deck.name,
            cards,
            now_seconds=int(now.timestamp()),
            guid=lambda: secrets.token_urlsafe(8),
        )
        return AnkiFile(deck.name, write_package(export))


def _card(card: Any, labels: list[str]) -> dict[str, Any]:
    return {
        "id": str(card.id),
        "kind": card.kind,
        "front": card.front,
        "back": card.back,
        "created_at": card.created_at.isoformat(),
        "labels": sorted(labels),
    }
