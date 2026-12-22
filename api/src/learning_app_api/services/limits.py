"""Refuses, for a while, whoever asks too much (D-134)."""

import hmac
import math
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from learning_app_api.services.context import Context, TooManyRequests
from learning_app_api.store import limits as store

WINDOW = timedelta(minutes=1)
# At least SIGN_IN_WAIT_MINUTES: the counts of wrong passwords go with the others.
KEEP = timedelta(days=1)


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
    """A sign-in or a sign-up: each costs the computation of a fingerprint (D-164)."""
    with context.database.write() as session:
        key = _key(context, "sign-in address", address, now)
        count = store.count_request(session, key, now=now)
    if count > context.settings.sign_in_rate_limit_address:
        raise TooManyRequests(retry_after=int(WINDOW.total_seconds()))


def count_sign_in(context: Context, identifier: str, *, now: datetime) -> None:
    """One more attempt under this identifier, or a refusal if there were too many. To call before
    the password is checked, in its own transaction: a refusal raised later would erase the count,
    and attempts sent together would all be checked before the first one counts.

    The same for an identifier that nobody has. An attempt refused here is not counted: insisting
    does not make the wait longer."""
    settings = context.settings
    key, wait = _sign_in_key(context, identifier), timedelta(minutes=settings.sign_in_wait_minutes)
    with context.database.write() as session:
        found = store.find_count(session, key)
        left = found.started_at + wait - now if found else timedelta(0)
        if found and found.count >= settings.sign_in_attempts and left > timedelta(0):
            minutes = math.ceil(left / timedelta(minutes=1))
            raise TooManyRequests(
                "sign_in_blocked", limit=minutes, retry_after=math.ceil(left.total_seconds())
            )
        store.count_again(session, key, after=now - wait, now=now)


def forget_sign_in(context: Context, session: Session, identifier: str) -> None:
    """The right password: the next mistakes start from zero."""
    store.forget_count(session, _sign_in_key(context, identifier))


def forget_requests(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.forget_requests(session, now - KEEP)


def _key(context: Context, kind: str, who: str, now: datetime) -> str:
    """Says nothing about who it is: an address is never written down, and its fingerprint
    changes every day."""
    minute = int(now.timestamp() // WINDOW.total_seconds())
    secret = context.key_for(f"requests {now.date()}")
    return f"{minute} {hmac.new(secret, f'{kind} {who}'.encode(), 'sha256').hexdigest()}"


def _sign_in_key(context: Context, identifier: str) -> str:
    """Neither the day nor the minute: the count lasts past midnight."""
    secret = context.key_for("sign-in attempts")
    return f"sign-in {hmac.new(secret, identifier.encode(), 'sha256').hexdigest()}"
