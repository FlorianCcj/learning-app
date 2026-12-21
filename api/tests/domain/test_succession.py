"""D-38: who comes next."""

from datetime import UTC, datetime
from uuid import UUID

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.access.succession import Heir, order_of_succession

A, B, C, D, E = (UUID(int=n) for n in range(1, 6))


def day(n: int) -> datetime:
    return datetime(2026, 1, n, tzinfo=UTC)


def test_a_deck_goes_to_its_oldest_owner_then_to_the_oldest_access() -> None:
    heirs = [
        Heir(A, Right.READ, day(1)),
        Heir(B, Right.OWN, day(5)),
        Heir(C, Right.MANAGE, day(3)),
        Heir(D, Right.OWN, day(4)),
        Heir(E, Right.EDIT, None),
    ]
    assert order_of_succession(heirs, label=False) == [D, B, A, C, E]


def test_a_label_by_right_then_by_age() -> None:
    heirs = [
        Heir(A, Right.READ, day(1)),
        Heir(B, Right.EDIT, day(2)),
        Heir(C, Right.MANAGE, day(3)),
        Heir(D, Right.READ, day(4), moderator=True),
        Heir(E, Right.OWN, day(5)),
    ]
    assert order_of_succession(heirs, label=True) == [E, D, C, B, A]
