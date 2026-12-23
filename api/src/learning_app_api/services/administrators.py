"""The administrators of the instance: the only role it has (D-14, D-161, D-166). It is read again
at each request, and goes with the account."""

import hmac
from datetime import datetime
from hashlib import sha256
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.services.access import require_account
from learning_app_api.services.context import Conflict, Context, Forbidden, Refused
from learning_app_api.services.limits import count_install_code
from learning_app_api.store import account_deletions as deletion_store
from learning_app_api.store import administrators as store
from learning_app_api.store.tables import User


def is_admin(session: Session, user: User) -> bool:
    return store.is_administrator(session, user.id)


def is_last_admin(session: Session, user: User) -> bool:
    """Without them, nobody deals with the reports. Someone whose account is being deleted does not
    count: they can change their mind, but nobody can rely on it (D-80)."""
    return is_admin(session, user) and not store.has_other(session, user.id)


def become_admin(
    context: Context, person: UUID | None, *, pseudonym: str, code: str, now: datetime
) -> None:
    """With the install code of the configuration, which works once. `pseudonym`: the account that
    the person saw when they typed it."""
    with context.database.read() as session:
        me = require_account(session, person)
        if me.pseudonym != pseudonym:
            raise Conflict("account_changed")
        _refuse_admin(session, me)
        holder = me.id
    # Kept whatever happens next.
    count_install_code(context, holder, now=now)
    # Checked, marked as used and exchanged for the role in one transaction: the same code sent
    # twice at once works once.
    with context.database.write() as session:
        me = require_account(session, person)
        if deletion_store.find(session, me.id):
            raise Forbidden("account_being_deleted")
        _refuse_admin(session, me)
        fingerprint = _fingerprint(code)
        # Both, always: the duration does not say which one failed.
        right, used = _is_configured(context, fingerprint), store.is_used(session, fingerprint)
        if not right or used:
            raise Refused("install_code_wrong")
        store.mark_used(session, fingerprint, now=now)
        store.add(session, me.id)


def _refuse_admin(session: Session, user: User) -> None:
    """Before the code is looked at: it stays good for someone else."""
    if is_admin(session, user):
        raise Conflict("already_admin")


def _is_configured(context: Context, fingerprint: str) -> bool:
    configured = context.settings.install_code
    expected = _fingerprint(configured.get_secret_value() if configured else "")
    return hmac.compare_digest(fingerprint, expected) and configured is not None


def _fingerprint(code: str) -> str:
    """No key: changing SESSION_SECRET must not make a used code good again (D-166). The spaces
    around do not count, as in the configuration."""
    # surrogatepass: half a character, which only a program can send, is not a crash.
    return sha256(code.strip().encode(errors="surrogatepass")).hexdigest()
