"""What the rest of the code expects from the database, on a file as on Turso (D-141)."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta, timezone

import pytest
from sqlalchemy import ForeignKey, MetaData, func, select, text, update
from sqlalchemy.exc import DBAPIError, IntegrityError, StatementError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from learning_app_api.store.engine import Database, writer
from learning_app_api.store.tables import Table


class Sample(DeclarativeBase):
    """Tables that only exist in this test, with the types of the real ones."""

    metadata = MetaData(naming_convention=Table.metadata.naming_convention)
    type_annotation_map = Table.type_annotation_map


class Link(Sample):
    __tablename__ = "sample_links"
    id: Mapped[int] = mapped_column(primary_key=True)
    places: Mapped[int]
    opened_at: Mapped[datetime]


class Use(Sample):
    __tablename__ = "sample_uses"
    id: Mapped[int] = mapped_column(primary_key=True)
    link_id: Mapped[int] = mapped_column(ForeignKey(Link.id, ondelete="CASCADE"))


NOON = datetime(2026, 12, 20, 12, tzinfo=UTC)


@pytest.fixture
def sample(database: Database) -> Database:
    with writer(database.engine).begin() as connection:
        Sample.metadata.create_all(connection)
        connection.execute(Link.__table__.insert().values(id=1, places=5, opened_at=NOON))
    return database


def count(database: Database, table: type[Sample]) -> int:
    with database.read() as session:
        return session.scalar(select(func.count()).select_from(table))


def test_write_keeps_everything(sample: Database) -> None:
    with sample.write() as session:
        session.add_all([Use(link_id=1), Use(link_id=1)])

    assert count(sample, Use) == 2


def test_write_keeps_nothing_after_an_error(sample: Database) -> None:
    with pytest.raises(RuntimeError), sample.write() as session:
        session.add(Use(link_id=1))
        session.flush()
        raise RuntimeError

    assert count(sample, Use) == 0


def test_read_keeps_nothing(sample: Database) -> None:
    with sample.read() as session:
        session.add(Use(link_id=1))
        session.flush()

    assert count(sample, Use) == 0


def test_a_missing_link_is_refused(sample: Database) -> None:
    with pytest.raises(IntegrityError), sample.write() as session:
        session.add(Use(link_id=999))


def test_a_duplicate_is_refused(sample: Database) -> None:
    with pytest.raises(IntegrityError), sample.write() as session:
        session.add(Link(id=1, places=1, opened_at=NOON))


def test_deleting_a_parent_deletes_its_children(sample: Database) -> None:
    with sample.write() as session:
        session.add(Use(link_id=1))
    with sample.write() as session:
        session.delete(session.get(Link, 1))

    assert count(sample, Use) == 0


def test_dates_come_back_in_utc(sample: Database) -> None:
    paris = datetime(2026, 12, 20, 13, tzinfo=timezone(timedelta(hours=1)))
    with sample.write() as session:
        session.add(Link(id=2, places=1, opened_at=paris))

    with sample.read() as session:
        stored = session.get(Link, 2).opened_at
    assert stored == paris
    assert stored.tzinfo is UTC


def test_a_date_without_time_zone_is_refused(sample: Database) -> None:
    with pytest.raises(StatementError, match="time zone"), sample.write() as session:
        session.add(Link(id=2, places=1, opened_at=datetime(2026, 12, 20)))


def test_places_are_not_given_twice_at_the_same_time(sample: Database) -> None:
    def take(_: int) -> int:
        with sample.write() as session:
            free = update(Link).where(Link.id == 1, Link.places > 0)
            return session.execute(free.values(places=Link.places - 1)).rowcount

    with ThreadPoolExecutor(20) as people:
        given = sum(people.map(take, range(20)))

    assert given == 5


def test_what_write_reads_cannot_change_before_it_writes(sample: Database) -> None:
    def read_then_write(_: int) -> None:
        with sample.write() as session:
            link = session.get(Link, 1)
            link.places = link.places + 1

    with ThreadPoolExecutor(8) as people:
        list(people.map(read_then_write, range(8)))

    with sample.read() as session:
        assert session.get(Link, 1).places == 13


def test_search_ignores_accents_and_case(sample: Database) -> None:
    with sample.write() as session:
        session.execute(
            text(
                "CREATE VIRTUAL TABLE sample_search USING"
                " fts5(front, tokenize='unicode61 remove_diacritics 2')"
            )
        )
        session.execute(text("INSERT INTO sample_search VALUES ('Élève')"))
        found = session.execute(text("SELECT * FROM sample_search WHERE front MATCH 'eleve'"))

        assert found.scalars().all() == ["Élève"]


def test_an_error_never_shows_what_was_sent(database: Database) -> None:
    """#52, D-60: these messages end up in the logs."""
    with pytest.raises(DBAPIError) as failure, database.read() as session:
        session.execute(text("SELECT :email FROM nowhere"), {"email": "nina@example.com"})
    assert "nowhere" in str(failure.value)
    assert "nina@example.com" not in str(failure.value)
