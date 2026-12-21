"""Who may do what: pure rules. The paths come from the database, which decides nothing."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum, StrEnum
from uuid import UUID


class Right(IntEnum):
    """Each right includes the ones below it (D-21)."""

    READ = 1
    EDIT = 2
    MANAGE = 3
    OWN = 4
    CREATE = 5


class Origin(StrEnum):
    CREATOR = "creator"
    DIRECT = "direct"
    # Given to an address, and not opened yet.
    INVITATION = "invitation"
    FOLDER = "folder"
    DECK = "deck"
    # Given to a group that the person is a member of.
    GROUP = "group"
    # A reading link that the person opened (D-97).
    LINK = "link"
    # A public deck: read by every account (D-46).
    PUBLIC = "public"


@dataclass(frozen=True)
class Path:
    """One way to reach an object."""

    right: Right
    origin: Origin
    # The folder or the deck it goes through.
    via: UUID | None = None


def best(paths: Iterable[Path | None]) -> Path | None:
    """The highest right wins: no path takes anything away from another (D-39)."""
    return max((path for path in paths if path), key=lambda path: path.right, default=None)


def through_folder(path: Path, folder: UUID) -> Path:
    """A folder gives at most the right to edit what it holds (D-70)."""
    return Path(min(path.right, Right.EDIT), Origin.FOLDER, folder)


def through_deck(path: Path, deck: UUID) -> Path:
    """A deck gives its right on its cards, but a card keeps its own creator."""
    if path.origin is Origin.FOLDER:
        return path
    return Path(min(path.right, Right.MANAGE), Origin.DECK, deck)


def can_give(mine: Right, given: Right) -> bool:
    """At most one's own right (D-39). Nobody gives the role of creator this way (D-67)."""
    return mine >= Right.MANAGE and given <= min(mine, Right.OWN)


def can_take_back(mine: Right, held: Right) -> bool:
    """Owners are equal; below, only a lower right than one's own."""
    return mine >= Right.OWN or (mine >= Right.MANAGE and held < mine)
