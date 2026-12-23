"""Refuses, for a while, whoever asks too much (D-134)."""

import hmac
import math
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.services.context import Context, TooManyRequests
from learning_app_api.store import limits as store

WINDOW = timedelta(minutes=1)
# At least SIGN_IN_WAIT_MINUTES: the counts of wrong passwords go with the others.
KEEP = timedelta(days=1)
# What an attempt is for: each kind is counted apart.
SIGN_IN = "sign-in"
TYPED_AGAIN = "password-check"
INSTALL_CODE = "install-code"


def count_request(
    context: Context, *, token: str | None, address: str | None, now: datetime
) -> None:
    """By session, and by address for all its sessions together."""
    settings = context.settings
    limits = (
        ("session", token, settings.rate_limit_session),
        ("address", address, settings.rate_limit_address),
    )
    with context.database.write() as session:
        counts = [
            (store.count_request(session, _key(context, kind, who, now), now=now), limit)
            for kind, who, limit in limits
            if who
        ]
    if any(count > limit for count, limit in counts):
        raise TooManyRequests


def count_sign_in_address(context: Context, address: str, *, now: datetime) -> None:
    """A sign-in, a sign-up, a change of password, or recovery codes asked for: each costs the
    computation of a fingerprint (D-164)."""
    limit = context.settings.sign_in_rate_limit_address
    _count_address(context, "sign-in address", address, limit, now=now)


def count_recovery_address(context: Context, address: str, *, now: datetime) -> None:
    """A recovery code that is tried. Apart from the sign-ins: those of a whole school do not close
    the only way left to someone (D-160)."""
    limit = context.settings.recovery_rate_limit_address
    _count_address(context, "recovery address", address, limit, now=now)


def count_sign_in(context: Context, identifier: str, *, now: datetime) -> None:
    """One more attempt under this identifier. The same for one that nobody has."""
    key = _attempts_key(context, SIGN_IN, identifier)
    _count_attempt(context, key, "sign_in_blocked", now=now)


def forget_sign_in(context: Context, session: Session, identifier: str) -> None:
    """The right password: the next mistakes start from zero."""
    store.forget_count(session, _attempts_key(context, SIGN_IN, identifier))


def count_password_check(context: Context, person: UUID, *, now: datetime) -> None:
    """One more attempt by someone signed in, who types their password again. Apart from the
    sign-ins: nobody can block it without a session of that person (D-160)."""
    key = _attempts_key(context, TYPED_AGAIN, str(person))
    _count_attempt(context, key, "current_password_blocked", now=now)


def forget_password_checks(context: Context, session: Session, person: UUID) -> None:
    store.forget_count(session, _attempts_key(context, TYPED_AGAIN, str(person)))


def count_install_code(context: Context, person: UUID, *, now: datetime) -> None:
    """One more attempt by this account, and by no other. Never forgotten by hand: once an
    administrator, a person does not come back here (D-161)."""
    key = _attempts_key(context, INSTALL_CODE, str(person))
    _count_attempt(context, key, "install_code_blocked", now=now)


def forget_requests(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.forget_requests(session, now - KEEP)


def _count_address(context: Context, kind: str, address: str, limit: int, *, now: datetime) -> None:
    with context.database.write() as session:
        count = store.count_request(session, _key(context, kind, address, now), now=now)
    if count > limit:
        raise TooManyRequests(retry_after=int(WINDOW.total_seconds()))


def _count_attempt(context: Context, key: str, blocked: str, *, now: datetime) -> None:
    """One more, or a refusal with the code `blocked` if there were too many. To call before the
    password or the install code is checked, in its own transaction: a refusal raised later would
    erase the count, and attempts sent together would all be checked before the first one counts.

    An attempt refused here is not counted: insisting does not make the wait longer."""
    settings = context.settings
    wait = timedelta(minutes=settings.sign_in_wait_minutes)
    with context.database.write() as session:
        found = store.find_count(session, key)
        left = found.started_at + wait - now if found else timedelta(0)
        if found and found.count >= settings.sign_in_attempts and left > timedelta(0):
            minutes = math.ceil(left / timedelta(minutes=1))
            raise TooManyRequests(
                blocked, limit=minutes, retry_after=math.ceil(left.total_seconds())
            )
        store.count_again(session, key, after=now - wait, now=now)


def _key(context: Context, kind: str, who: str, now: datetime) -> str:
    """Says nothing about who it is: an address is never written down, and its fingerprint
    changes every day."""
    minute = int(now.timestamp() // WINDOW.total_seconds())
    secret = context.key_for(f"requests {now.date()}")
    return f"{minute} {hmac.new(secret, f'{kind} {who}'.encode(), 'sha256').hexdigest()}"


def _attempts_key(context: Context, kind: str, who: str) -> str:
    """Neither the day nor the minute: the count lasts past midnight."""
    secret = context.key_for(f"{kind} attempts")
    return f"{kind} {hmac.new(secret, who.encode(), 'sha256').hexdigest()}"
