from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import CursorResult, delete, func, select, update
from sqlalchemy.orm import Session

from learning_app_api.store.accounts import ACCOUNT
from learning_app_api.store.tables import CardErrorReport, Notification, NotificationSetting, User


def who_wants(session: Session, persons: Iterable[UUID], type_: str) -> list[UUID]:
    """Those who have an account and did not turn this type off."""
    off = select(NotificationSetting.user_id).where(NotificationSetting.type == type_)
    return list(
        session.scalars(
            select(User.id).where(
                User.id.in_(list(persons)), User.kind == ACCOUNT, User.id.not_in(off)
            )
        )
    )


def add(session: Session, notifications: Iterable[Notification]) -> None:
    session.add_all(notifications)


def list_for(
    session: Session,
    person: UUID,
    *,
    type_: str | None,
    unread: bool,
    before: UUID | None,
    size: int,
) -> list[Notification]:
    """The newest first."""
    query = select(Notification).where(Notification.user_id == person)
    if type_:
        query = query.where(Notification.type == type_)
    if unread:
        query = query.where(Notification.read_at.is_(None))
    if before:
        query = query.where(Notification.id < before)
    return list(session.scalars(query.order_by(Notification.id.desc()).limit(size)))


def count_unread(session: Session, person: UUID) -> int:
    return session.scalar(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == person, Notification.read_at.is_(None))
    )


def mark_read(
    session: Session, person: UUID, notification_id: UUID | None, *, now: datetime
) -> None:
    """One of theirs, or all of them."""
    query = update(Notification).where(
        Notification.user_id == person, Notification.read_at.is_(None)
    )
    if notification_id:
        query = query.where(Notification.id == notification_id)
    session.execute(query.values(read_at=now))


def turned_off(session: Session, person: UUID) -> set[str]:
    return set(
        session.scalars(
            select(NotificationSetting.type).where(NotificationSetting.user_id == person)
        )
    )


def turn(session: Session, person: UUID, type_: str, *, on: bool) -> None:
    session.execute(
        delete(NotificationSetting).where(
            NotificationSetting.user_id == person, NotificationSetting.type == type_
        )
    )
    if not on:
        session.add(NotificationSetting(user_id=person, type=type_))


def forget(session: Session, before: datetime) -> int:
    session.execute(delete(CardErrorReport).where(CardErrorReport.closed_at < before))
    found: CursorResult = session.execute(
        delete(Notification).where(Notification.created_at < before)
    )
    return found.rowcount


def add_error(
    session: Session, card_id: UUID, author: UUID, message: str, *, now: datetime
) -> CardErrorReport:
    report = CardErrorReport(card_id=card_id, author_id=author, message=message, created_at=now)
    session.add(report)
    session.flush()
    return report


def find_error(session: Session, report_id: UUID) -> CardErrorReport | None:
    return session.get(CardErrorReport, report_id)


def find_errors(session: Session, report_ids: Iterable[UUID]) -> dict[UUID, CardErrorReport]:
    rows = session.scalars(select(CardErrorReport).where(CardErrorReport.id.in_(list(report_ids))))
    return {report.id: report for report in rows}
