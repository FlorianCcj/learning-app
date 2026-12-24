from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import delete
from sqlalchemy.orm import Session

from learning_app_api.store.tables import ImportDraft


def replace_draft(
    session: Session, person: UUID, content: dict[str, Any], *, now: datetime
) -> ImportDraft:
    """One import at a time per person: nobody fills the database with files never confirmed."""
    session.execute(
        delete(ImportDraft).where(ImportDraft.user_id == person, ImportDraft.report.is_(None))
    )
    draft = ImportDraft(user_id=person, content=content, created_at=now)
    session.add(draft)
    session.flush()
    return draft


def find_draft(session: Session, draft_id: UUID) -> ImportDraft | None:
    return session.get(ImportDraft, draft_id)


def delete_drafts_before(session: Session, limit: datetime) -> int:
    return session.execute(delete(ImportDraft).where(ImportDraft.created_at < limit)).rowcount
