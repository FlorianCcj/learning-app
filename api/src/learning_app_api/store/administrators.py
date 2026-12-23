"""The administrators of the instance, and the install codes already used (D-166). Decides
nothing."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from learning_app_api.store.accounts import ACCOUNT
from learning_app_api.store.tables import AccountDeletion, Administrator, UsedInstallCode, User


def is_administrator(session: Session, person: UUID) -> bool:
    return session.get(Administrator, person) is not None


def add(session: Session, person: UUID) -> None:
    session.add(Administrator(user_id=person))


def has_other(session: Session, person: UUID) -> bool:
    """Someone else with the role, whose account is neither erased nor being deleted. An account
    that the previous version of the app erased keeps its row: it does not count."""
    others = (
        select(Administrator)
        .join(User, User.id == Administrator.user_id)
        .where(
            Administrator.user_id != person,
            User.kind == ACCOUNT,
            ~exists().where(AccountDeletion.user_id == Administrator.user_id),
        )
    )
    return bool(session.scalar(select(others.exists())))


def is_used(session: Session, fingerprint: str) -> bool:
    return session.get(UsedInstallCode, fingerprint) is not None


def mark_used(session: Session, fingerprint: str, *, now: datetime) -> None:
    session.add(UsedInstallCode(fingerprint=fingerprint, used_at=now))
