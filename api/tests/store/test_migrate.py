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


def test_undoing_erases_what_depends_on_the_rows_it_deletes(context, database_url: str) -> None:
    """0016 and 0013 forget deleted decks and cards: their cards and progress go with them
    (#22). The migrations run without foreign keys, so nothing cascades by itself."""
    from uuid import uuid7  # noqa: PLC0415

    from tests.services.conftest import NOW, account  # noqa: PLC0415

    from learning_app_api.domain.review.schedule import Grade  # noqa: PLC0415
    from learning_app_api.services.decks import add_card, create_deck, delete_card  # noqa: PLC0415
    from learning_app_api.services.review import rate_card  # noqa: PLC0415
    from learning_app_api.services.trash import delete_later  # noqa: PLC0415

    lea = account(context, "lea")
    for name in ("Corbeille", "Gardé"):
        deck = create_deck(context, lea, name, now=NOW).deck.id
        card = add_card(context, lea, deck, front="f", back="b", now=NOW).id
        rate_card(context, lea, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    delete_later(context, lea, deck, now=NOW)
    kept = create_deck(context, lea, "Cartes", now=NOW).deck.id
    card = add_card(context, lea, kept, front="f", back="b", now=NOW).id
    rate_card(context, lea, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    delete_card(context, lea, card, now=NOW)

    undo(database_url, target="0012")

    with open_engine(database_url).connect() as connection:
        count = lambda table: connection.exec_driver_sql(f"SELECT count(*) FROM {table}").scalar()  # noqa: E731, S608
        assert (count("decks"), count("cards"), count("progress")) == (2, 1, 1)


@pytest.mark.parametrize("by_hand", [["--undo-to", "0001"], ["--online"]])
def test_an_online_database_is_only_changed_when_told_so(
    monkeypatch: pytest.MonkeyPatch, by_hand: list[str]
) -> None:
    """#55: with the address and the token alone, as in docs/deployment.md. Without the option,
    starting the app on this machine must not touch it."""
    for name, value in {
        "APP_ENV": "development",
        "PUBLIC_URL": "http://localhost:3000",
        "DATABASE_URL": "libsql://example.turso.io",
        "DATABASE_AUTH_TOKEN": "token",
    }.items():
        monkeypatch.setenv(name, value)
    (url, token), target = module.read_arguments(by_hand)
    assert (url, token) == ("libsql://example.turso.io", "token")
    assert target == (by_hand[1] if len(by_hand) > 1 else None)
    with pytest.raises(ValueError, match="DATABASE_URL"):
        module.read_arguments([])
