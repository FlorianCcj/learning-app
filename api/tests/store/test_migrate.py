import pytest
import sqlalchemy as sa
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations

from learning_app_api.store import migrate as module
from learning_app_api.store.engine import Database, open_engine, writer
from learning_app_api.store.migrate import (
    current_revision,
    expected_revision,
    migrate,
    refuse_broken_links,
    revisions,
    undo,
)
from learning_app_api.store.tables import Table


def test_brings_an_empty_database_to_the_expected_revision(empty_database_url: str) -> None:
    migrate(empty_database_url)

    with Database(empty_database_url).read() as session:
        assert current_revision(session) == expected_revision() is not None


def test_running_again_changes_nothing(database_url: str) -> None:
    migrate(database_url)

    with Database(database_url).read() as session:
        assert current_revision(session) == expected_revision()


def test_migrations_create_exactly_the_tables_of_the_code(database: Database) -> None:
    with database.engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Table.metadata) == []


def create_parent_and_child(connection: sa.Connection) -> Operations:
    for statement in (
        "CREATE TABLE parents (id INTEGER PRIMARY KEY, title TEXT)",
        "CREATE TABLE children (id INTEGER PRIMARY KEY,"
        " parent_id INTEGER REFERENCES parents (id) ON DELETE CASCADE)",
        "INSERT INTO parents VALUES (1, 'a')",
        "INSERT INTO children VALUES (1, 1)",
    ):
        connection.exec_driver_sql(statement)
    return Operations(MigrationContext.configure(connection))


def test_changing_a_table_does_not_delete_the_rows_that_point_to_it(
    empty_database_url: str,
) -> None:
    engine = open_engine(empty_database_url, foreign_keys=False)
    with writer(engine).begin() as connection:
        with create_parent_and_child(connection).batch_alter_table("parents") as table:
            table.alter_column("title", nullable=False)
        refuse_broken_links(connection)

        assert connection.exec_driver_sql("SELECT count(*) FROM children").scalar() == 1


def test_a_migration_that_breaks_a_link_is_refused(empty_database_url: str) -> None:
    engine = open_engine(empty_database_url, foreign_keys=False)
    with pytest.raises(RuntimeError, match="children"), writer(engine).begin() as connection:
        create_parent_and_child(connection)
        connection.exec_driver_sql("DELETE FROM parents")
        refuse_broken_links(connection)


def test_a_migration_that_fails_halfway_leaves_nothing(database_url: str, monkeypatch) -> None:
    def half(_config, _target) -> None:
        connection = _config.attributes["connection"]
        connection.exec_driver_sql("CREATE TABLE half_done (id INTEGER PRIMARY KEY)")
        connection.exec_driver_sql("INSERT INTO nowhere VALUES (1)")

    monkeypatch.setattr(module.command, "upgrade", half)
    with pytest.raises(sa.exc.DBAPIError):
        migrate(database_url)

    assert "half_done" not in sa.inspect(open_engine(database_url)).get_table_names()


def test_the_previous_version_starts_on_a_newer_database(database_url: str) -> None:
    with writer(open_engine(database_url)).begin() as connection:
        connection.exec_driver_sql("UPDATE alembic_version SET version_num = 'newer'")

    migrate(database_url)

    with Database(database_url).read() as session:
        assert current_revision(session) == "newer"


STEPS = list(zip(revisions()[1:], revisions()[:-1], strict=True))


@pytest.mark.parametrize(("before", "after"), STEPS)
def test_every_migration_can_be_undone(empty_database_url: str, before: str, after: str) -> None:
    def tables() -> sa.MetaData:
        found = sa.MetaData()
        found.reflect(open_engine(empty_database_url))
        return found

    migrate(empty_database_url, target=before)
    original = tables()
    migrate(empty_database_url, target=after)
    undo(empty_database_url, target=before)

    with open_engine(empty_database_url).connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), original) == []
    migrate(empty_database_url, target=after)
