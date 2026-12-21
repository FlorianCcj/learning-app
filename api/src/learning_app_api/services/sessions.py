"""Recognizes a browser. A session is a secret it sends back; the database only keeps its
fingerprint, so that a copy of the database opens nothing."""

import secrets
from datetime import datetime, timedelta
from hashlib import sha256
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.services.context import AccountRequired, Context
from learning_app_api.store import sessions as store
from learning_app_api.store.accounts import GUEST
from learning_app_api.store.tables import User

TOKEN_BYTES = 32
# A visit is written down at most once in this time, not at each request.
SEEN_PRECISION = timedelta(hours=1)


def identify(context: Context, token: str | None, *, now: datetime) -> UUID | None:
    """The person behind a session, or None if it is unknown, over or not allowed any more."""
    if not token:
        return None
    settings = context.settings
    key = _fingerprint(token)
    with context.database.read() as session:
        found = store.find_session(session, key)
        if found is None:
            return None
        login, person = found
        days = settings.guest_inactivity_days if person.kind == GUEST else settings.session_days
        away = now - login.last_seen_at
        if away > timedelta(days=days):
            return None
        if person.kind == GUEST and not settings.anonymous_enabled:
            return None
        person_id = person.id
        nearly_deleted = person.kind == GUEST and away > timedelta(
            days=days - settings.guest_warning_days
        )
    if away > SEEN_PRECISION:
        with context.database.write() as session:
            store.mark_seen(session, key, now=now)
            if nearly_deleted:
                store.mark_nearly_deleted(session, person_id, now=now)
    return person_id


def open_guest_session(context: Context, session: Session, *, now: datetime) -> tuple[UUID, str]:
    """A person without an account (D-45), and the secret that their browser will send."""
    if not context.settings.anonymous_enabled:
        raise AccountRequired
    person = store.add_person(session, kind=GUEST, now=now)
    return person.id, open_session(session, person, now=now)


def open_session(session: Session, person: User, *, now: datetime) -> str:
    """The secret that the browser will send."""
    token = secrets.token_urlsafe(TOKEN_BYTES)
    store.add_session(session, _fingerprint(token), person, now=now)
    return token


def close_session(context: Context, token: str | None) -> None:
    if token:
        with context.database.write() as session:
            store.delete_session(session, _fingerprint(token))


def delete_old_sessions(context: Context, now: datetime) -> int:
    settings = context.settings
    days = max(settings.session_days, settings.guest_inactivity_days)
    with context.database.write() as session:
        return store.delete_sessions(session, now - timedelta(days=days))


def _fingerprint(token: str) -> str:
    return sha256(token.encode()).hexdigest()
