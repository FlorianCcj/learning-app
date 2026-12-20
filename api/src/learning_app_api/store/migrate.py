"""Brings the database to the version this code expects.

`python -m learning_app_api.store.migrate` runs before the API starts; running it again
changes nothing. With `--undo-to 0004`, it goes back to that version instead, and what the
later migrations added is lost.
"""

from argparse import ArgumentParser
from collections.abc import Callable
from functools import cache

from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Connection
from sqlalchemy.orm import Session

from learning_app_api.config import Settings
from learning_app_api.store.engine import Database, open_engine, writer


def _alembic() -> Config:
    config = Config()
    config.set_main_option("script_location", "learning_app_api.store:migrations")
    return config


@cache
def revisions() -> tuple[str, ...]:
    """Every version this code knows, the newest first."""
    scripts = ScriptDirectory.from_config(_alembic()).walk_revisions()
    return tuple(script.revision for script in scripts)


def expected_revision() -> str:
    return revisions()[0]


def is_usable(revision: str | None) -> bool:
    """A version unknown to this code is a newer one: the app was put back to its previous
    version. It works, because a migration stays compatible with the version before it."""
    return revision == expected_revision() or _is_newer(revision)


def _is_newer(revision: str | None) -> bool:
    return revision is not None and revision not in revisions()


def current_revision(session: Session) -> str | None:
    return MigrationContext.configure(session.connection()).get_current_revision()


def migrate(url: str, auth_token: str | None = None, target: str = "head") -> None:
    """All the missing migrations are applied, or none."""

    def upgrade(connection: Connection, config: Config) -> None:
        if not _is_newer(MigrationContext.configure(connection).get_current_revision()):
            command.upgrade(config, target)

    _change(url, auth_token, upgrade)


def undo(url: str, auth_token: str | None = None, *, target: str) -> None:
    """Goes back to an older version, or changes nothing. Run by a person: it deletes data."""
    _change(url, auth_token, lambda _, config: command.downgrade(config, target))


def _change(url: str, auth_token: str | None, change: Callable[[Connection, Config], None]) -> None:
    # SQLite changes a table by copying then dropping it. With foreign keys on, the drop
    # would also delete the rows that point to it. They are checked at the end instead.
    engine = open_engine(url, auth_token, foreign_keys=False)
    with writer(engine).begin() as connection:
        config = _alembic()
        config.attributes["connection"] = connection
        change(connection, config)
        refuse_broken_links(connection)
    engine.dispose()


def refuse_broken_links(connection: Connection) -> None:
    broken = connection.exec_driver_sql("PRAGMA foreign_key_check").first()
    if broken:
        raise RuntimeError(f"a migration leaves rows of {broken[0]} that point to nothing")


if __name__ == "__main__":
    settings = Settings()
    token = settings.database_auth_token
    database = (settings.database_url, token.get_secret_value() if token else None)
    parser = ArgumentParser()
    parser.add_argument("--undo-to", metavar="REVISION", choices=revisions())
    if target := parser.parse_args().undo_to:
        undo(*database, target=target)
    else:
        migrate(*database)
    with Database(*database).read() as session:
        print(f"database at revision {current_revision(session)}")
