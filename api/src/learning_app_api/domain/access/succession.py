"""Who comes next when the creator of an object leaves or hands it over (D-38, D-67). Pure:
the persons are given with what they hold and since when."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from learning_app_api.domain.access.right import Right


@dataclass(frozen=True)
class Heir:
    person: UUID
    right: Right
    # When they got the access they have now. None: through a deck or a folder, undated.
    since: datetime | None
    # For a group: its moderators come after its owners (D-38).
    moderator: bool = False


def order_of_succession(heirs: list[Heir], *, label: bool) -> list[UUID]:
    """A deck or a card: the owners, the oldest first, then whoever has had access the longest.
    A label: its owners, moderators, managers, editors, then readers, the oldest first in each.
    Public reading never counts: it is not given here."""

    def rank(heir: Heir) -> int:
        if heir.right >= Right.OWN:
            return 0
        if not label:
            return 1
        if heir.moderator:
            return 1
        return 2 + (Right.MANAGE - heir.right)

    def key(heir: Heir) -> tuple[int, bool, float, str]:
        since = heir.since.timestamp() if heir.since else 0.0
        return (rank(heir), heir.since is None, since, str(heir.person))

    return [heir.person for heir in sorted(heirs, key=key)]
