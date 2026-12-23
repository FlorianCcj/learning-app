from datetime import datetime
from uuid import UUID

from sqlalchemy import CursorResult, delete, select, update
from sqlalchemy.orm import Session

from learning_app_api.store.tables import LoginSession, User


def add_person(session: Session, *, kind: str, now: datetime) -> User:
    person = User(kind=kind, created_at=now)
    session.add(person)
    session.flush()
    return person


def add_session(session: Session, token_hash: str, person: User, *, now: datetime) -> None:
    session.add(
        LoginSession(token_hash=token_hash, user_id=person.id, created_at=now, last_seen_at=now)
    )


def find_session(session: Session, token_hash: str) -> tuple[LoginSession, User] | None:
    found = session.execute(
        select(LoginSession, User)
        .join(User, User.id == LoginSession.user_id)
        .where(LoginSession.token_hash == token_hash)
    ).first()
    return (found[0], found[1]) if found else None


def mark_seen(session: Session, token_hash: str, *, now: datetime) -> None:
    session.execute(
        update(LoginSession).where(LoginSession.token_hash == token_hash).values(last_seen_at=now)
    )


def mark_nearly_deleted(session: Session, person: UUID, *, now: datetime) -> None:
    session.get_one(User, person).nearly_deleted_at = now


def delete_session(session: Session, token_hash: str) -> None:
    session.execute(delete(LoginSession).where(LoginSession.token_hash == token_hash))


def sign_out_everywhere(session: Session, person: UUID) -> None:
    session.execute(delete(LoginSession).where(LoginSession.user_id == person))


def delete_sessions(session: Session, before: datetime) -> int:
    found: CursorResult = session.execute(
        delete(LoginSession).where(LoginSession.last_seen_at < before)
    )
    return found.rowcount
