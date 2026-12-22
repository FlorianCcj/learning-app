import hmac
import secrets
from dataclasses import dataclass
from typing import Self

from learning_app_api.config import Settings
from learning_app_api.store.engine import Database


@dataclass(frozen=True)
class Context:
    """What every use case needs. Built once, when the app starts."""

    settings: Settings
    database: Database
    secret: bytes

    @classmethod
    def open(cls, settings: Settings) -> Self:
        token = settings.database_auth_token
        return cls(
            settings=settings,
            database=Database(settings.database_url, token.get_secret_value() if token else None),
            # Only development starts without one: what it protects then ends with the app.
            secret=settings.session_secret.get_secret_value().encode()
            if settings.session_secret
            else secrets.token_bytes(32),
        )

    def key_for(self, purpose: str) -> bytes:
        """A key of its own for each use of the secret."""
        return hmac.new(self.secret, purpose.encode(), "sha256").digest()


class UseCaseError(Exception):
    """A use case that cannot go on. The code is for the site, which translates it (D-86)."""

    def __init__(self, code: str, *, limit: int | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.limit = limit


class AccountRequired(UseCaseError):
    def __init__(self) -> None:
        super().__init__("account_required")


class NotFound(UseCaseError):
    """Also raised for an object that exists but that the person cannot read."""


class Forbidden(UseCaseError):
    """The person can see the object, but not do this to it."""

    def __init__(self, code: str = "right_too_low") -> None:
        super().__init__(code)


class Refused(UseCaseError):
    """What was sent cannot be accepted as it is."""


class Conflict(UseCaseError):
    """Someone changed the object since the person saw it."""


class TooManyRequests(UseCaseError):
    """`limit`: the minutes to wait, for the site. `retry_after`: the same in seconds, for a
    program. When they are known."""

    def __init__(
        self,
        code: str = "too_many_requests",
        *,
        limit: int | None = None,
        retry_after: int | None = None,
    ) -> None:
        super().__init__(code, limit=limit)
        self.retry_after = retry_after
