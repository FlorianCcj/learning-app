"""Every test gets its own database: a new file, or the Turso server given by
TEST_DATABASE_URL (`make test-turso`), emptied first."""

import os
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from learning_app_api.config import Settings
from learning_app_api.main import create_app
from learning_app_api.services.context import Context
from learning_app_api.store.engine import Database, open_engine, writer
from learning_app_api.store.migrate import migrate

MakeSettings = Callable[..., Settings]


def empty(engine: Engine) -> None:
    with writer(engine).begin() as connection:
        tables = connection.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).scalars()
        for table in list(tables):
            connection.exec_driver_sql(f'DROP TABLE IF EXISTS "{table}"')


@pytest.fixture
def empty_database_url(tmp_path: Path) -> str:
    """A database before any migration."""
    shared = os.environ.get("TEST_DATABASE_URL")
    if not shared:
        return f"sqlite:///{tmp_path / 'test.db'}"
    empty(open_engine(shared, foreign_keys=False))
    return shared


@pytest.fixture
def database_url(empty_database_url: str) -> str:
    migrate(empty_database_url)
    return empty_database_url


@pytest.fixture
def database(database_url: str) -> Database:
    return Database(database_url)


@pytest.fixture
def make_settings(monkeypatch: pytest.MonkeyPatch) -> MakeSettings:
    """Settings that start in development; a test changes what it is about."""

    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)

    def make(**changes: object) -> Settings:
        defaults = {
            "app_env": "development",
            # `account(context, "admin")` in the services, `join("admin")` in the routes.
            "admin_google_ids": "google-admin,mock:admin@example.com",
            "auth_mode": "mock",
            "public_url": "http://localhost:3000",
            "database_url": "sqlite:///unused.db",
        }
        return Settings(**{**defaults, **changes})

    return make


@pytest.fixture
def context(make_settings: MakeSettings, database_url: str) -> Context:
    return Context.open(make_settings(database_url=database_url))


@pytest.fixture
def make_client(make_settings: MakeSettings, database_url: str) -> Callable[..., TestClient]:
    def make(**changes: object) -> TestClient:
        app = create_app(make_settings(**{"database_url": database_url} | changes))
        # What a browser sends with every write made from the site.
        return TestClient(app, headers={"origin": "http://localhost:3000"})

    return make


@pytest.fixture
def client(make_client: Callable[..., TestClient]) -> TestClient:
    return make_client()
