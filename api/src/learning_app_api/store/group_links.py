"""Links and codes to enter a group, and who used them. Decides nothing."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import GroupLink, GroupLinkUse, User


def add_link(
    session: Session,
    group_id: UUID,
    code: str,
    *,
    by: UUID,
    now: datetime,
    expires_at: datetime | None,
    max_uses: int | None,
    needs_approval: bool,
) -> GroupLink:
    link = GroupLink(
        group_id=group_id,
        code=code,
        created_by=by,
        created_at=now,
        expires_at=expires_at,
        max_uses=max_uses,
        needs_approval=needs_approval,
    )
    session.add(link)
    session.flush()
    return link


def code_taken(session: Session, code: str) -> bool:
    return session.scalar(select(GroupLink.id).where(GroupLink.code == code)) is not None


def find_link(session: Session, link_id: UUID) -> GroupLink | None:
    return session.get(GroupLink, link_id)


def find_by_code(session: Session, code: str) -> GroupLink | None:
    return session.scalar(select(GroupLink).where(GroupLink.code == code))


def links_of(session: Session, group_id: UUID, now: datetime) -> list[GroupLink]:
    """Those that can still be used by date. Most recent first."""
    return list(
        session.scalars(
            select(GroupLink)
            .where(
                GroupLink.group_id == group_id,
                (GroupLink.expires_at.is_(None)) | (GroupLink.expires_at > now),
            )
            .order_by(GroupLink.created_at.desc())
        )
    )


def use_counts(session: Session, link_ids: list[UUID]) -> dict[UUID, int]:
    rows = session.execute(
        select(GroupLinkUse.link_id, func.count())
        .where(GroupLinkUse.link_id.in_(link_ids))
        .group_by(GroupLinkUse.link_id)
    )
    return {link: count for link, count in rows}


def find_use(session: Session, link_id: UUID, person: UUID) -> GroupLinkUse | None:
    return session.scalar(
        select(GroupLinkUse).where(GroupLinkUse.link_id == link_id, GroupLinkUse.user_id == person)
    )


def find_use_by_id(session: Session, use_id: UUID) -> GroupLinkUse | None:
    return session.get(GroupLinkUse, use_id)


def add_use(
    session: Session, link_id: UUID, person: UUID, *, show_name: bool, waiting: bool, now: datetime
) -> GroupLinkUse:
    use = GroupLinkUse(
        link_id=link_id, user_id=person, show_name=show_name, used_at=now, waiting=waiting
    )
    session.add(use)
    session.flush()
    return use


def waiting_on(session: Session, group_id: UUID) -> list[tuple[GroupLinkUse, User]]:
    """The requests that wait for someone responsible, oldest first."""
    return [
        (use, user)
        for use, user in session.execute(
            select(GroupLinkUse, User)
            .join(GroupLink, GroupLink.id == GroupLinkUse.link_id)
            .join(User, User.id == GroupLinkUse.user_id)
            .where(GroupLink.group_id == group_id, GroupLinkUse.waiting)
            .order_by(GroupLinkUse.used_at)
        )
    ]


def waiting_of(session: Session, person: UUID, group_id: UUID) -> GroupLinkUse | None:
    return session.scalar(
        select(GroupLinkUse)
        .join(GroupLink, GroupLink.id == GroupLinkUse.link_id)
        .where(
            GroupLink.group_id == group_id,
            GroupLinkUse.user_id == person,
            GroupLinkUse.waiting,
        )
    )


def delete_links_before(session: Session, before: datetime) -> int:
    return session.execute(
        delete(GroupLink).where(GroupLink.expires_at.is_not(None), GroupLink.expires_at < before)
    ).rowcount
