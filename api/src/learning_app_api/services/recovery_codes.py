"""Recovery codes: they open an account whose password is lost (D-160, D-165)."""

from dataclasses import dataclass, field
from typing import Literal

State = Literal["ready", "none", "unreadable"]


@dataclass(frozen=True)
class RecoveryCodes:
    """Unreadable is a state, not a refusal: the person can ask for new ones."""

    state: State
    # Empty unless ready. Never printed: an object can end up in the logs.
    codes: tuple[str, ...] = field(default=(), repr=False)
