"""Recovery codes: they open an account whose password is lost (D-160, D-165).

The only place that uses their key. All those of an account are encrypted together: they are
replaced together.
"""

import hmac
import secrets
from base64 import urlsafe_b64encode
from dataclasses import dataclass, field
from typing import Literal
from uuid import UUID

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.orm import Session

from learning_app_api.domain.codes import RECOVERY_LENGTH, new_code, read_code, shown
from learning_app_api.services.context import Context
from learning_app_api.store import recovery_codes as store

State = Literal["ready", "none", "unreadable"]


@dataclass(frozen=True)
class RecoveryCodes:
    """Unreadable is a state, not a refusal: the person can ask for new ones."""

    state: State
    # Empty unless ready. Never printed: an object can end up in the logs.
    codes: tuple[str, ...] = field(default=(), repr=False)


def give_codes(context: Context, session: Session, person: UUID) -> tuple[str, ...]:
    """New ones, as shown on screen. The former ones, if there are some, do not work any more."""
    codes = [
        new_code(secrets.choice, RECOVERY_LENGTH) for _ in range(context.settings.recovery_codes)
    ]
    sealed = _cipher(context, person).encrypt("\n".join(codes).encode()).decode()
    store.replace_sealed(session, person, sealed)
    return tuple(shown(code) for code in codes)


def read_codes(context: Context, session: Session, person: UUID) -> RecoveryCodes:
    sealed = store.find_sealed(session, person)
    if sealed is None:
        return RecoveryCodes("none")
    codes = _unseal(context, person, sealed)
    if codes is None:
        return RecoveryCodes("unreadable")
    return RecoveryCodes("ready", tuple(shown(code) for code in codes))


def opens(context: Context, person: UUID, sealed: str, typed: str) -> bool:
    """Compared with every code, without stopping at the right one. Never an error: a text that is
    not a code is a wrong code."""
    code = read_code(typed, RECOVERY_LENGTH)
    codes = _unseal(context, person, sealed)
    if code is None or codes is None:
        return False
    return any([hmac.compare_digest(code, one) for one in codes])


def _unseal(context: Context, person: UUID, sealed: str) -> list[str] | None:
    """None: SESSION_SECRET has changed, or it is the row of someone else."""
    try:
        return _cipher(context, person).decrypt(sealed).decode().split("\n")
    except InvalidToken:
        return None


def _cipher(context: Context, person: UUID) -> Fernet:
    """A key for each account: a row copied to another one opens nothing."""
    return Fernet(urlsafe_b64encode(context.key_for(f"recovery codes {person}")))
