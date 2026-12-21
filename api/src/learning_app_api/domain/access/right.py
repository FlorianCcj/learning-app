from enum import IntEnum
from uuid import UUID


class Right(IntEnum):
    """Each right includes the ones below it (D-21)."""

    READ = 1
    EDIT = 2
    MANAGE = 3
    OWN = 4
    CREATE = 5


def effective_right(person: UUID | None, *, creator_id: UUID) -> Right | None:
    """The highest right a person has on an object. Creating it is the only path so far."""
    return Right.CREATE if person is not None and person == creator_id else None
