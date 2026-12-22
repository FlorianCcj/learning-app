"""Everything the database holds, to show that nothing was kept, or where something is."""

from sqlalchemy import text

from learning_app_api.store.engine import Database


def read_all(database: Database) -> dict[str, list[dict[str, object]]]:
    """Every column of every table, read from the database and not from the code: a table that the
    code forgot would be there too."""
    with database.read() as session:
        tables = session.execute(
            text("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")
        ).scalars()
        return {
            table: [
                dict(row)
                for row in session.execute(text(f'SELECT * FROM "{table}"')).mappings()  # noqa: S608
            ]
            for table in list(tables)
        }


def places_of(database: Database, words: str) -> set[tuple[str, str]]:
    """The tables and the columns where these words are written."""
    return {
        (table, column)
        for table, rows in read_all(database).items()
        for row in rows
        for column, value in row.items()
        if words in (value.decode(errors="replace") if isinstance(value, bytes) else str(value))
    }
