"""Deleting rows during a migration. Migrations run without foreign keys (see `migrate`), so
`ON DELETE CASCADE` and `SET NULL` do nothing by themselves: this does what they would, from
the foreign keys of the database as it is at that revision, not from the code of today."""

from sqlalchemy import Connection

type Reference = tuple[str, str, str, str]


def delete_rows(connection: Connection, table: str, condition: str) -> None:
    """`condition`: SQL written in the migration, never from outside."""
    _delete(connection, table, condition, _references(connection), frozenset())


def _references(connection: Connection) -> dict[str, list[Reference]]:
    """For each table, the (child, column, parent column, on delete) that point to it."""
    tables = connection.exec_driver_sql(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).scalars()
    found: dict[str, list[Reference]] = {}
    for child in list(tables):
        for row in connection.exec_driver_sql(f'PRAGMA foreign_key_list("{child}")'):
            parent, column, to, on_delete = row[2], row[3], row[4], row[6]
            found.setdefault(parent, []).append((child, column, to or "id", on_delete.upper()))
    return found


def _delete(
    connection: Connection,
    table: str,
    condition: str,
    references: dict[str, list[Reference]],
    seen: frozenset[str],
) -> None:
    for child, column, to, on_delete in references.get(table, []):
        chosen = f'SELECT "{to}" FROM "{table}" WHERE {condition}'  # noqa: S608
        if on_delete == "CASCADE" and child not in seen:
            _delete(connection, child, f'"{column}" IN ({chosen})', references, seen | {table})
        elif on_delete == "SET NULL":
            connection.exec_driver_sql(
                f'UPDATE "{child}" SET "{column}" = NULL WHERE "{column}" IN ({chosen})'  # noqa: S608
            )
    connection.exec_driver_sql(f'DELETE FROM "{table}" WHERE {condition}')  # noqa: S608
