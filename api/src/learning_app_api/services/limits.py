"""Refuses, for a while, whoever asks too much (D-134)."""

import hmac
from datetime import datetime, timedelta

from learning_app_api.services.context import Context, TooManyRequests
from learning_app_api.store import limits as store

WINDOW = timedelta(minutes=1)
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


def forget_requests(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.forget_requests(session, now - KEEP)


def _key(context: Context, kind: str, who: str, now: datetime) -> str:
    """Says nothing about who it is: an address is never written down, and its fingerprint
    changes every day."""
    minute = int(now.timestamp() // WINDOW.total_seconds())
    secret = context.key_for(f"requests {now.date()}")
    return f"{minute} {hmac.new(secret, f'{kind} {who}'.encode(), 'sha256').hexdigest()}"
