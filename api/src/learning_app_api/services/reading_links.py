"""Reading links: a deck or a folder read without an account, by whoever has the link, within
limits that its author can take back (D-97, CA-68)."""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.services import clock
from learning_app_api.services.access import require_account
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.sessions import open_guest_session
from learning_app_api.services.sharing import TargetKind, check_content, reached, take_out_others
from learning_app_api.store import access as access_store
from learning_app_api.store import links as store
from learning_app_api.store.tables import Deck, Label, ReadingLink

TOKEN_BYTES = 24
# Bounds of what the author chooses. Kept here: nobody has asked to change them.
MAX_DAYS = 365
MAX_USES = 10_000


@dataclass(frozen=True)
class LinkSummary:
    id: UUID
    created_at: datetime
    expires_at: datetime
    max_uses: int | None
    use_count: int


@dataclass(frozen=True)
class CreatedLink:
    id: UUID
    # Shown once: only its fingerprint is kept.
    token: str


@dataclass(frozen=True)
class OpenedLink:
    kind: TargetKind
    id: UUID
    # Set when the link opened a session without an account: the browser must keep it.
    new_session: str | None


def create_link(
    context: Context,
    person: UUID | None,
    kind: TargetKind,
    target_id: UUID,
    *,
    max_uses: int | None,
    days: int,
    now: datetime,
) -> CreatedLink:
    """By whoever manages the deck or the folder, with an account: a guest shares nothing (D-45,
    #49). Without the use without an account, no link.
    `max_uses`: None for as many browsers as want."""
    settings = context.settings
    if not settings.anonymous_enabled:
        raise Refused("reading_links_disabled")
    if kind is TargetKind.CARD:
        raise Refused("reading_link_target")
    if max_uses is not None and not 1 <= max_uses <= MAX_USES:
        raise Refused("reading_link_uses", limit=MAX_USES)
    if not 1 <= days <= MAX_DAYS:
        raise Refused("reading_link_days", limit=MAX_DAYS)
    token = secrets.token_urlsafe(TOKEN_BYTES)
    with context.database.write() as session:
        me = require_account(session, person)
        target, _ = reached(session, me.id, kind, target_id, Right.MANAGE)
        if kind is TargetKind.LABEL and not access_store.is_shared(session, target, now):
            check_content(session, me.id, target)
        expires_at = now + timedelta(days=days)
        link = store.add_link(
            session,
            target,
            me.id,
            _fingerprint(token),
            expires_at=expires_at,
            max_uses=max_uses,
            now=now,
        )
        return CreatedLink(link.id, token)


def list_links(
    context: Context, person: UUID | None, kind: TargetKind, target_id: UUID, *, now: datetime
) -> list[LinkSummary]:
    with context.database.read() as session:
        target, _ = reached(session, person, kind, target_id, Right.MANAGE)
        links = store.links_on(session, target, now) if kind is not TargetKind.CARD else []
        counts = store.use_counts(session, [link.id for link in links])
        return [
            LinkSummary(
                link.id, link.created_at, link.expires_at, link.max_uses, counts.get(link.id, 0)
            )
            for link in links
        ]


def revoke_link(context: Context, person: UUID | None, link_id: UUID) -> None:
    """Who opened it loses the access it gave."""
    with context.database.write() as session:
        link = store.find_link(session, link_id)
        if link is None:
            raise NotFound("reading_link_not_found")
        target, _ = reached(session, person, *_target_of(link), Right.MANAGE)
        session.delete(link)
        session.flush()
        _back_to_a_tag(session, target)


def open_link(context: Context, person: UUID | None, token: str, *, now: datetime) -> OpenedLink:
    """Coming back with the same browser does not count again."""
    if not context.settings.anonymous_enabled:
        raise NotFound("reading_link_not_found")
    with context.database.write() as session:
        link = store.find_by_fingerprint(session, _fingerprint(token), now)
        if link is None:
            raise NotFound("reading_link_not_found")
        new_session = None
        if person is None or not store.has_used(session, link, person):
            if link.max_uses is not None and (
                store.use_counts(session, [link.id]).get(link.id, 0) >= link.max_uses
            ):
                raise Refused("reading_link_used_up")
            if person is None:
                person, new_session = open_guest_session(context, session, now=now)
            store.add_use(session, link, person, now)
        kind, target_id = _target_of(link)
        return OpenedLink(kind, target_id, new_session)


def delete_old_links(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        labels = store.labels_with_links_before(session, now)
        deleted = store.delete_links_before(session, now)
        for label in labels:
            _back_to_a_tag(session, label, now)
        return deleted


def _back_to_a_tag(session: Session, target: Deck | Label, now: datetime | None = None) -> None:
    """A label that nothing shares any more only holds what its creator put there."""
    if isinstance(target, Label) and not access_store.is_shared(
        session, target, now or clock.now()
    ):
        take_out_others(session, target)


def _target_of(link: ReadingLink) -> tuple[TargetKind, UUID]:
    if link.deck_id:
        return TargetKind.DECK, link.deck_id
    return TargetKind.LABEL, link.label_id


def _fingerprint(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
