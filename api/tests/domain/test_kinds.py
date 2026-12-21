"""D-79, D-117: each notification has one type; some types cannot be turned off."""

from learning_app_api.domain.notifications.kinds import (
    IMPOSED,
    TYPES,
    NotificationKind,
    NotificationType,
)


def test_every_kind_has_a_type() -> None:
    assert set(TYPES) == set(NotificationKind)
    assert set(TYPES.values()) <= set(NotificationType)


def test_what_asks_for_an_answer_is_always_shown() -> None:
    assert NotificationType.TRANSFER in IMPOSED
    assert NotificationType.SHARE not in IMPOSED
