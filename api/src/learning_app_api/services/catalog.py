"""Public decks (D-46, D-71, D-72, D-110, D-111). An account reads any of them; one enters the
reviews only once added. Public tags give no right and are searched as one whatever the
spelling."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.labels.names import key_of
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import reached_deck, require_account
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.labels import accepted_public_tags
from learning_app_api.services.notifications import named, notify, opens
from learning_app_api.store import catalog as store
from learning_app_api.store import labels as label_store
from learning_app_api.store import reports as reports_store

# A language code, as the browser gives it: "fr", "en", "pt-BR".
LANGUAGE = re.compile(r"^[a-z]{2,3}(-[A-Za-z]{2,4})?$")
# Suggestions shown while typing a public tag.
MOST_SUGGESTIONS = 10


@dataclass(frozen=True)
class CatalogDeck:
    id: UUID
    name: str
    creator: str | None
    card_count: int
    public_tags: list[str]
    language: str | None
    published_at: datetime


@dataclass(frozen=True)
class TagSuggestion:
    name: str
    deck_count: int


@dataclass(frozen=True)
class Publication:
    public: bool
    # Prepared by an import, or chosen: those who manage the deck see them before it is
    # public (CA-105).
    public_tags: list[str]
    language: str | None


def publish(
    context: Context,
    person: UUID | None,
    deck_id: UUID,
    *,
    public_tags: list[str],
    language: str | None,
    now: datetime,
) -> None:
    """By who manages the deck; changes the tags and the language of a public one. The creator
    is told when someone else publishes it (D-71)."""
    if language is not None and not LANGUAGE.match(language):
        raise Refused("language_not_valid")
    tags = accepted_public_tags(context, public_tags)
    with context.database.write() as session:
        me = require_account(session, person)
        deck, _ = reached_deck(session, me.id, deck_id, Right.MANAGE)
        if deck.erase_at is not None:
            raise Refused("deck_deleted")
        was_public = store.find_publication(session, deck.id) is not None
        removal = reports_store.find_removal(session, deck.id)
        if not was_public and removal is not None and not removal.republish_allowed:
            raise Refused("republish_needs_admin")
        label_store.replace_public_tags(session, deck, tags)
        store.publish(session, deck.id, by=me.id, language=language, now=now)
        if not was_public and deck.creator_id != me.id:
            notify(
                session,
                [deck.creator_id],
                NotificationKind.DECK_PUBLISHED,
                actor=me.id,
                target=opens(deck),
                now=now,
                name=named(deck),
            )


def make_private(
    context: Context, person: UUID | None, deck_id: UUID, *, later: bool, now: datetime
) -> None:
    """It leaves the catalog at once. Later: those who added it keep it for a while, to copy it;
    at once: they lose it. Their progress and the copies stay (D-72)."""
    with context.database.write() as session:
        me = require_account(session, person)
        deck, _ = reached_deck(session, me.id, deck_id, Right.MANAGE)
        if store.find_publication(session, deck.id) is None:
            return
        days = context.settings.deck_private_grace_days
        store.unpublish(session, deck.id, now + timedelta(days=days) if later else None)
        adders = store.adders_of(session, deck.id)
        notify(
            session,
            adders,
            NotificationKind.DECK_PRIVATE_LATER if later else NotificationKind.DECK_PRIVATE,
            actor=me.id,
            target=opens(deck) if later else None,
            now=now,
            name=named(deck),
            **({"days": days} if later else {}),
        )


def read_publication(context: Context, person: UUID | None, deck_id: UUID) -> Publication:
    with context.database.read() as session:
        deck, path = reached_deck(session, person, deck_id)
        public = store.find_publication(session, deck.id)
        if public is None and path.right < Right.MANAGE:
            return Publication(False, [], None)
        tags = label_store.public_tags_of(session, deck)
        return Publication(public is not None, tags, public.language if public else None)


def list_catalog(
    context: Context,
    person: UUID | None,
    *,
    text: str = "",
    tags: list[str] | None = None,
    language: str | None = None,
) -> list[CatalogDeck]:
    """For accounts only (D-46). Several tags add up (D-110)."""
    with context.database.read() as session:
        require_account(session, person)
        rows = store.catalog(session)
        all_tags = store.tags_of_decks(session, [deck.id for deck, *_ in rows])
        wanted = {key_of(tag) for tag in tags or [] if key_of(tag)}
        searched = key_of(text)
        found = []
        for deck, publication, creator, count in rows:
            keys = {tag.key for tag in all_tags.get(deck.id, [])}
            if searched and searched not in key_of(deck.name):
                continue
            if not wanted <= keys:
                continue
            if language and publication.language != language:
                continue
            found.append(
                CatalogDeck(
                    deck.id,
                    deck.name,
                    creator,
                    count,
                    [tag.name for tag in all_tags.get(deck.id, [])],
                    publication.language,
                    publication.published_at,
                )
            )
        return found


def suggest_tags(context: Context, person: UUID | None, text: str) -> list[TagSuggestion]:
    """While typing: those already on public decks, with how many (D-111)."""
    with context.database.read() as session:
        require_account(session, person)
        typed = key_of(text)
        found = [
            TagSuggestion(name, count)
            for key, name, count in store.tag_counts(session)
            if key.startswith(typed) or (typed and typed in key)
        ]
        found.sort(key=lambda tag: (-tag.deck_count, key_of(tag.name)))
        return found[:MOST_SUGGESTIONS]


def end_graces(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.delete_graces_before(session, now)
