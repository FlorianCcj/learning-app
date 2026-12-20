from dataclasses import dataclass
from typing import Self

from learning_app_api.config import Settings
from learning_app_api.store.engine import Database


@dataclass(frozen=True)
class Context:
    """What every use case needs. Built once, when the app starts."""

    settings: Settings
    database: Database

    @classmethod
    def open(cls, settings: Settings) -> Self:
        token = settings.database_auth_token
        return cls(
            settings=settings,
            database=Database(settings.database_url, token.get_secret_value() if token else None),
        )
