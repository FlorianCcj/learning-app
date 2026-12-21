from datetime import datetime

from sqlalchemy import CursorResult, delete
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from learning_app_api.store.tables import RequestCount


def count_request(session: Session, key: str, *, now: datetime) -> int:
    """One more under this key: how many that makes."""
    query = insert(RequestCount).values(key=key, count=1, started_at=now)
    return session.scalar(
        query.on_conflict_do_update(
            index_elements=[RequestCount.key], set_={"count": RequestCount.count + 1}
        ).returning(RequestCount.count)
    )


def forget_requests(session: Session, before: datetime) -> int:
    found: CursorResult = session.execute(
        delete(RequestCount).where(RequestCount.started_at < before)
    )
    return found.rowcount
