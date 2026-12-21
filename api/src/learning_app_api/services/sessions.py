"""Recognizes a browser. A session is a secret it sends back; the database only keeps its
fingerprint, so that a copy of the database opens nothing."""

import secrets
from datetime import datetime, timedelta
from hashlib import sha256
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.services.context import AccountRequired, Context
from learning_app_api.store import sessions as store

GUEST = "guest"
TOKEN_BYTES = 32
# A visit is written down at most once in this time, not at each request.
SEEN_PRECISION = timedelta(hours=1)


def identify(context: Context, token: str | None, *, now: datetime) -> UUID | None:
    """The person behind a session, or None if it is unknown, over or not allowed any more."""
    if not token:
        return None
    key = _fingerprint(token)
    with context.database.read() as session:
        found = store.find_session(session, key)
        if found is None:
            return None
        login, person = found
        if now - login.last_seen_at > timedelta(days=context.settings.session_days):
            return None
        if person.kind == GUEST and not context.settings.anonymous_enabled:
            return None
        person_id, last_seen_at = person.id, login.last_seen_at
    if now - last_seen_at > SEEN_PRECISION:
        with context.database.write() as session:
            store.mark_seen(session, key, now=now)
    return person_id


def open_guest_session(context: Context, session: Session, *, now: datetime) -> tuple[UUID, str]:
    """A person without an account (D-45), and the secret that their browser will send."""
    if not context.settings.anonymous_enabled:
        raise AccountRequired
    token = secrets.token_urlsafe(TOKEN_BYTES)
    person = store.add_person(session, kind=GUEST, now=now)
    store.add_session(session, _fingerprint(token), person, now=now)
    return person.id, token


def _fingerprint(token: str) -> str:
    return sha256(token.encode()).hexdigest()
