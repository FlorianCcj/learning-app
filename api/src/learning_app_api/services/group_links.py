"""Entering a group by a link or a code (D-95, D-112, D-121). The person asks; with approval,
someone responsible lets them in. Nobody enters without their own request (D-116)."""

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.codes import GROUP_LENGTH, new_code, read_code, shown
from learning_app_api.services.access import require_account
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.groups import full_name, responsible, role_of, tracked_by
from learning_app_api.store import class_tracking as tracking_store
from learning_app_api.store import group_links as store
from learning_app_api.store import groups as group_store
from learning_app_api.store.tables import GroupLink

# Beyond, a link is no longer a link to a class: kept in the code, not a setting.
MAX_DAYS = 365
MAX_USES = 10_000


class Entry(StrEnum):
    # In the group.
    MEMBER = "member"
    # Waits for someone responsible.
    WAITING = "waiting"


@dataclass(frozen=True)
class GroupLinkSummary:
    id: UUID
    # As shown in class, in two groups of four.
    code: str
    expires_at: datetime | None
    max_uses: int | None
    uses: int
    needs_approval: bool


@dataclass(frozen=True)
class JoinRequest:
    id: UUID
    pseudonym: str
    # Only if they chose to show it to those responsible (D-96).
    name: str | None
    asked_at: datetime


@dataclass(frozen=True)
class GroupLinks:
    links: list[GroupLinkSummary]
    requests: list[JoinRequest]


@dataclass(frozen=True)
class CodePreview:
    group_id: UUID
    group_name: str
    needs_approval: bool
    # Already in it, or already waiting: nothing to ask.
    entry: Entry | None
    # Who will see the progress (CA-77).
    tracked_by: list[str]


@dataclass(frozen=True)
class Joined:
    group_id: UUID
    entry: Entry


def create_link(
    context: Context,
    person: UUID | None,
    group_id: UUID,
    *,
    max_uses: int | None,
    days: int | None,
    needs_approval: bool,
    now: datetime,
) -> GroupLinkSummary:
    """Limited in uses, in time or both: at least one (D-95). Those responsible only."""
    if max_uses is None and days is None:
        raise Refused("group_link_unlimited")
    if max_uses is not None and not 1 <= max_uses <= MAX_USES:
        raise Refused("group_link_uses", limit=MAX_USES)
    if days is not None and not 1 <= days <= MAX_DAYS:
        raise Refused("group_link_days", limit=MAX_DAYS)
    with context.database.write() as session:
        me = require_account(session, person)
        group, _ = responsible(session, me.id, group_id)
        code = new_code(secrets.choice, GROUP_LENGTH)
        while store.code_taken(session, code):
            code = new_code(secrets.choice, GROUP_LENGTH)
        link = store.add_link(
            session,
            group.id,
            code,
            by=me.id,
            now=now,
            expires_at=now + timedelta(days=days) if days else None,
            max_uses=max_uses,
            needs_approval=needs_approval,
        )
        return _summary(link, 0)


def list_links(
    context: Context, person: UUID | None, group_id: UUID, *, now: datetime
) -> GroupLinks:
    with context.database.read() as session:
        me = require_account(session, person)
        group, _ = responsible(session, me.id, group_id)
        links = store.links_of(session, group.id, now)
        counts = store.use_counts(session, [link.id for link in links])
        return GroupLinks(
            [_summary(link, counts.get(link.id, 0)) for link in links],
            [
                JoinRequest(
                    use.id,
                    user.pseudonym or "",
                    full_name(user) if use.show_name else None,
                    use.used_at,
                )
                for use, user in store.waiting_on(session, group.id)
            ],
        )


def set_approval(
    context: Context, person: UUID | None, link_id: UUID, needs_approval: bool
) -> None:
    """For the next ones: nobody already in leaves (D-112)."""
    with context.database.write() as session:
        _managed(session, person, link_id).needs_approval = needs_approval


def revoke_link(context: Context, person: UUID | None, link_id: UUID) -> None:
    """The requests still waiting on it go with it."""
    with context.database.write() as session:
        session.delete(_managed(session, person, link_id))


def look_up(context: Context, person: UUID | None, code: str, *, now: datetime) -> CodePreview:
    """The name of the group, only for a code that can still be used (CA-81)."""
    with context.database.read() as session:
        me = require_account(session, person)
        link = _usable(session, code, now)
        group = group_store.find_group(session, link.group_id)
        if group is None:
            raise NotFound("group_code_not_valid")
        return CodePreview(
            group.id,
            group.name,
            link.needs_approval,
            _entry(session, me.id, group),
            tracked_by(session, group.id),
        )


def join(
    context: Context,
    person: UUID | None,
    code: str,
    *,
    show_name: bool | None,
    share_progress: bool = True,
    now: datetime,
) -> Joined:
    """Showing one's name is asked, never answered in advance (D-96)."""
    with context.database.write() as session:
        me = require_account(session, person)
        link = _usable(session, code, now)
        group = group_store.find_group(session, link.group_id)
        if group is None:
            raise NotFound("group_code_not_valid")
        already = _entry(session, me.id, group)
        if already:
            return Joined(group.id, already)
        if show_name is None:
            raise Refused("show_name_missing")
        used = store.use_counts(session, [link.id]).get(link.id, 0)
        if store.find_use(session, link.id, me.id) is None and (
            link.max_uses is not None and used >= link.max_uses
        ):
            raise Refused("group_link_used_up")
        use = store.find_use(session, link.id, me.id) or store.add_use(
            session, link.id, me.id, show_name=show_name, waiting=link.needs_approval, now=now
        )
        use.show_name = show_name
        tracking_store.set_sharing(session, group.id, me.id, share_progress, now)
        if link.needs_approval:
            use.waiting = True
            return Joined(group.id, Entry.WAITING)
        use.waiting = False
        group_store.add_member(session, group.id, me.id, show_name=show_name, now=now)
        return Joined(group.id, Entry.MEMBER)


def answer_requests(
    context: Context, person: UUID | None, request_ids: list[UUID], *, accept: bool, now: datetime
) -> None:
    """One by one or all at once (D-112). Declined, the place is given back (D-121)."""
    with context.database.write() as session:
        me = require_account(session, person)
        for request_id in request_ids:
            use = store.find_use_by_id(session, request_id)
            link = use and store.find_link(session, use.link_id)
            if use is None or link is None or not use.waiting:
                raise NotFound("join_request_not_found")
            responsible(session, me.id, link.group_id)
            if not accept:
                session.delete(use)
                continue
            use.waiting = False
            if group_store.find_membership(session, link.group_id, use.user_id) is None:
                group_store.add_member(
                    session, link.group_id, use.user_id, show_name=use.show_name, now=now
                )


def delete_old_group_links(context: Context, now: datetime) -> int:
    """Once expired for as long as an invitation lasts."""
    with context.database.write() as session:
        before = now - timedelta(days=context.settings.invitation_days)
        return store.delete_links_before(session, before)


def _usable(session: Session, typed: str, now: datetime) -> GroupLink:
    """Unknown, expired or revoked: the same answer, without the group's name (CA-81)."""
    code = read_code(typed, GROUP_LENGTH)
    link = code and store.find_by_code(session, code)
    if not link or (link.expires_at is not None and link.expires_at <= now):
        raise NotFound("group_code_not_valid")
    return link


def _entry(session: Session, person: UUID, group) -> Entry | None:
    if role_of(session, person, group) is not None:
        return Entry.MEMBER
    if store.waiting_of(session, person, group.id):
        return Entry.WAITING
    return None


def _managed(session: Session, person: UUID | None, link_id: UUID) -> GroupLink:
    link = store.find_link(session, link_id)
    if link is None or person is None:
        raise NotFound("group_link_not_found")
    responsible(session, person, link.group_id)
    return link


def _summary(link: GroupLink, uses: int) -> GroupLinkSummary:
    return GroupLinkSummary(
        link.id, shown(link.code), link.expires_at, link.max_uses, uses, link.needs_approval
    )
