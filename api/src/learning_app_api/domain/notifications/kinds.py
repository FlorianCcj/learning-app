"""What the app tells a person, and what they can turn off (D-54, D-79, D-117)."""

from enum import StrEnum


class NotificationType(StrEnum):
    """What a person chooses to see or not."""

    SHARE = "share"
    ACCESS_LOST = "access_lost"
    DECK_DELETED = "deck_deleted"
    DECK_PRIVATE = "deck_private"
    GROUP_INVITATION = "group_invitation"
    CARD_FOR_ALL = "card_for_all"
    DECK_PUBLISHED = "deck_published"
    REPORT = "report"
    CARD_ERROR = "card_error"
    TRANSFER = "transfer"
    CATALOG_REMOVAL = "catalog_removal"
    CLASS_TRACKING = "class_tracking"


# Always shown: each one asks for an answer, or protects the person.
IMPOSED = frozenset(
    {NotificationType.TRANSFER, NotificationType.CATALOG_REMOVAL, NotificationType.CLASS_TRACKING}
)


class NotificationKind(StrEnum):
    """One sentence each, written by the site in the language of the person (D-86)."""

    SHARE_RECEIVED = "share_received"
    ACCESS_LOST = "access_lost"
    CARDS_RESET = "cards_reset"
    CARD_SUSPENDED = "card_suspended"
    CARD_ERROR = "card_error"
    CARD_ERROR_FIXED = "card_error_fixed"
    CARD_ERROR_CLOSED = "card_error_closed"


TYPES: dict[NotificationKind, NotificationType] = {
    NotificationKind.SHARE_RECEIVED: NotificationType.SHARE,
    NotificationKind.ACCESS_LOST: NotificationType.ACCESS_LOST,
    NotificationKind.CARDS_RESET: NotificationType.CARD_FOR_ALL,
    NotificationKind.CARD_SUSPENDED: NotificationType.CARD_FOR_ALL,
    NotificationKind.CARD_ERROR: NotificationType.CARD_ERROR,
    NotificationKind.CARD_ERROR_FIXED: NotificationType.CARD_ERROR,
    NotificationKind.CARD_ERROR_CLOSED: NotificationType.CARD_ERROR,
}
