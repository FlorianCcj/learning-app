from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import Deck, Label, ReadingLink, ReadingLinkUse


def add_link(
    session: Session,
    target: Deck | Label,
    person: UUID,
    fingerprint: str,
    *,
    expires_at: datetime,
    max_uses: int | None,
    now: datetime,
) -> ReadingLink:
    link = ReadingLink(
        fingerprint=fingerprint,
        deck_id=target.id if isinstance(target, Deck) else None,
        label_id=target.id if isinstance(target, Label) else None,
        created_by=person,
        created_at=now,
        expires_at=expires_at,
        max_uses=max_uses,
    )
    session.add(link)
    session.flush()
    return link


def find_link(session: Session, link_id: UUID) -> ReadingLink | None:
    return session.get(ReadingLink, link_id)


def find_by_fingerprint(session: Session, fingerprint: str, now: datetime) -> ReadingLink | None:
    return session.scalar(
        select(ReadingLink).where(
            ReadingLink.fingerprint == fingerprint, ReadingLink.expires_at > now
        )
    )


def links_on(session: Session, target: Deck | Label, now: datetime) -> list[ReadingLink]:
    column = ReadingLink.deck_id if isinstance(target, Deck) else ReadingLink.label_id
    return list(
        session.scalars(
            select(ReadingLink)
            .where(column == target.id, ReadingLink.expires_at > now)
            .order_by(ReadingLink.created_at)
        )
    )


def use_counts(session: Session, link_ids: Iterable[UUID]) -> dict[UUID, int]:
    rows = session.execute(
        select(ReadingLinkUse.link_id, func.count())
        .where(ReadingLinkUse.link_id.in_(list(link_ids)))
        .group_by(ReadingLinkUse.link_id)
    )
    return {link: count for link, count in rows}


def has_used(session: Session, link: ReadingLink, person: UUID) -> bool:
    return session.get(ReadingLinkUse, (link.id, person)) is not None


def add_use(session: Session, link: ReadingLink, person: UUID, now: datetime) -> None:
    session.add(ReadingLinkUse(link_id=link.id, user_id=person, used_at=now))


def links_of(session: Session, person: UUID, now: datetime) -> list[ReadingLink]:
    """Those that the person opened and that still work."""
    return list(
        session.scalars(
            select(ReadingLink)
            .join(ReadingLinkUse, ReadingLinkUse.link_id == ReadingLink.id)
            .where(ReadingLinkUse.user_id == person, ReadingLink.expires_at > now)
        )
    )


def delete_links_before(session: Session, now: datetime) -> int:
    return session.execute(delete(ReadingLink).where(ReadingLink.expires_at <= now)).rowcount


def labels_with_links_before(session: Session, now: datetime) -> list[Label]:
    old = select(ReadingLink.label_id).where(
        ReadingLink.label_id.is_not(None), ReadingLink.expires_at <= now
    )
    return list(session.scalars(select(Label).where(Label.id.in_(old))))
