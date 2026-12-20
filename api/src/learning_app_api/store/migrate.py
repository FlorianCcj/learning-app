"""Brings the database to the version this code expects.

`python -m learning_app_api.store.migrate` runs before the API starts; running it again
changes nothing.
"""

from functools import cache

from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Connection
from sqlalchemy.orm import Session

from learning_app_api.config import Settings
from learning_app_api.store.engine import open_engine, writer


def _alembic() -> Config:
    config = Config()
    config.set_main_option("script_location", "learning_app_api.store:migrations")
    return config


@cache
def expected_revision() -> str | None:
    return ScriptDirectory.from_config(_alembic()).get_current_head()


def current_revision(session: Session) -> str | None:
    return MigrationContext.configure(session.connection()).get_current_revision()


def migrate(url: str, auth_token: str | None = None) -> None:
    """All the missing migrations are applied, or none."""
    # SQLite changes a table by copying then dropping it. With foreign keys on, the drop
    # would also delete the rows that point to it. They are checked at the end instead.
    engine = open_engine(url, auth_token, foreign_keys=False)
    with writer(engine).begin() as connection:
        config = _alembic()
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
        refuse_broken_links(connection)
    engine.dispose()


def refuse_broken_links(connection: Connection) -> None:
    broken = connection.exec_driver_sql("PRAGMA foreign_key_check").first()
    if broken:
        raise RuntimeError(f"a migration leaves rows of {broken[0]} that point to nothing")


if __name__ == "__main__":
    settings = Settings()
    token = settings.database_auth_token
    migrate(settings.database_url, token.get_secret_value() if token else None)
    print(f"database at revision {expected_revision()}")
