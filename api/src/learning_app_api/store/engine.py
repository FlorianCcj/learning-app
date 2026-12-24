"""Opens the database: a SQLite file, or Turso on Vercel (D-141, D-144).

Everything that differs between the two is in this file.
"""

import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from threading import Lock
from types import SimpleNamespace
from typing import Any

from sqlalchemy import Connection, Engine, create_engine, event
from sqlalchemy.dialects import registry
from sqlalchemy.dialects.sqlite.pysqlite import SQLiteDialect_pysqlite
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from learning_app_api.store.session import AppSession

LOCK_WAIT_SECONDS = 10


class Database:
    def __init__(self, url: str, auth_token: str | None = None) -> None:
        self.engine = open_engine(url, auth_token)
        self._one_writer = Lock()

    @contextmanager
    def read(self) -> Iterator[Session]:
        """One consistent view of the data. Nothing written here is kept."""
        with AppSession(self.engine) as session:
            yield session

    @contextmanager
    def write(self) -> Iterator[Session]:
        """One transaction: all of it is kept, or nothing if an error leaves the block.

        SQLite accepts one writer at a time, so keep it short. The lock is taken at the start:
        what is read inside (a right, a number of places left) cannot change before the write.

        Our own lock comes first: Turso's driver runs one call at a time per process, so a
        thread waiting for the database's lock would keep its holder from finishing.
        """
        with self._one_writer, AppSession(writer(self.engine)) as session, session.begin():
            yield session


def writer(engine: Engine) -> Engine:
    return engine.execution_options(writes=True)


def open_engine(url: str, auth_token: str | None = None, *, foreign_keys: bool = True) -> Engine:
    # isolation_level None: the driver opens no transaction by itself, `begin` below does it.
    # hide_parameters: an error, which ends up in the logs, never shows an address or a card (#52).
    if url.startswith("sqlite:"):
        engine = create_engine(
            url,
            connect_args={"timeout": LOCK_WAIT_SECONDS, "isolation_level": None},
            hide_parameters=True,
        )
    else:
        engine = create_engine(
            _turso_url(url),
            connect_args={"auth_token": auth_token or "", "isolation_level": None},
            # No pool: Turso closes an idle connection within seconds, and opening one is cheap.
            poolclass=NullPool,
            hide_parameters=True,
        )

    @event.listens_for(engine, "connect")
    def configure(connection: Any, _record: object) -> None:
        if isinstance(connection, sqlite3.Connection):
            connection.execute("PRAGMA foreign_keys = ON")  # always on with Turso
            connection.execute("PRAGMA journal_mode = WAL")  # readers do not wait for the writer

    @event.listens_for(engine, "begin")
    def begin(connection: Connection) -> None:
        if not foreign_keys:
            # In one call: Turso forgets the first instruction if the second comes separately,
            # and SQLite ignores it once a transaction is open.
            script = "PRAGMA foreign_keys = OFF; BEGIN IMMEDIATE"
            connection.connection.driver_connection.executescript(script)
        elif connection.get_execution_options().get("writes"):
            connection.exec_driver_sql("BEGIN IMMEDIATE")
        else:
            connection.exec_driver_sql("BEGIN")

    return engine


def _turso_url(url: str) -> URL:
    """`libsql://` is the address Turso gives; `http://` only serves a local test server."""
    parsed = make_url(url)
    scheme = "http" if parsed.drivername == "http" else "https"
    return parsed.set(drivername="sqlite+turso", query={"scheme": scheme})


class _TursoDialect(SQLiteDialect_pysqlite):
    """SQLAlchemy's own SQLite support, on top of Turso's driver.

    Turso publishes a package for this, but it has not been updated since May 2025 and
    does not install with Python 3.14.
    """

    driver = "turso"
    supports_statement_cache = True

    @classmethod
    def import_dbapi(cls) -> Any:
        import libsql  # only exists for Linux on Intel or AMD

        return SimpleNamespace(
            connect=lambda *args, **options: _Translated(libsql.connect(*args, **options)),
            paramstyle="qmark",
            sqlite_version_info=libsql.sqlite_version_info,
            **{name: getattr(sqlite3, name) for name in _ERRORS},
        )

    def create_connect_args(self, url: URL) -> tuple[list[str], dict[str, Any]]:
        port = f":{url.port}" if url.port else ""
        return [f"{url.query['scheme']}://{url.host}{port}"], {}

    def on_connect(self) -> Callable[[Any], None] | None:
        return None  # the parent registers Python functions, which a remote server cannot call


registry.register("sqlite.turso", __name__, "_TursoDialect")

_ERRORS = (
    "Error",
    "InterfaceError",
    "DatabaseError",
    "DataError",
    "OperationalError",
    "IntegrityError",
    "InternalError",
    "ProgrammingError",
    "NotSupportedError",
)


class _Translated:
    """A connection or cursor of Turso's driver that raises the errors of `sqlite3`.

    The driver raises ValueError for everything; SQLAlchemy and our code expect to tell a
    refused constraint from a lost connection.
    """

    def __init__(self, target: Any) -> None:
        self._target = target

    def __getattr__(self, name: str) -> Any:
        value = getattr(self._target, name)
        return self._translate(value) if callable(value) else value

    def _translate(self, method: Callable[..., Any]) -> Callable[..., Any]:
        def call(*args: Any, **options: Any) -> Any:
            try:
                result = method(*args, **options)
            except ValueError as error:
                refused = "constraint" in str(error).lower()
                kind = sqlite3.IntegrityError if refused else sqlite3.OperationalError
                raise kind(str(error)) from error
            return _Translated(result) if hasattr(result, "fetchone") else result

        return call
