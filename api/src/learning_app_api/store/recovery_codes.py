"""The recovery codes of an account: one row, encrypted by the service (D-165)."""

from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.store.tables import RecoveryCodes


def find_sealed(session: Session, person: UUID) -> str | None:
    found = session.get(RecoveryCodes, person)
    return found.sealed if found else None


def replace_sealed(session: Session, person: UUID, sealed: str) -> None:
    session.merge(RecoveryCodes(user_id=person, sealed=sealed))
