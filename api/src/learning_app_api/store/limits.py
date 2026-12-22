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


def find_count(session: Session, key: str) -> RequestCount | None:
    return session.get(RequestCount, key)


def count_again(session: Session, key: str, *, after: datetime, now: datetime) -> None:
    """One more, dated from now. The ones that stopped before `after` do not count any more."""
    found = find_count(session, key)
    if found is None:
        session.add(RequestCount(key=key, count=1, started_at=now))
        return
    found.count = found.count + 1 if found.started_at > after else 1
    found.started_at = now


def forget_count(session: Session, key: str) -> None:
    session.execute(delete(RequestCount).where(RequestCount.key == key))


def forget_requests(session: Session, before: datetime) -> int:
    found: CursorResult = session.execute(
        delete(RequestCount).where(RequestCount.started_at < before)
    )
    return found.rowcount
