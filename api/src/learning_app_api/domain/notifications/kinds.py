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
    DECK_DELETED_LATER = "deck_deleted_later"
    DECK_DELETED = "deck_deleted"
    DECK_DELETED_CARDS_KEPT = "deck_deleted_cards_kept"
    # The deletion was cancelled.
    DECK_KEPT = "deck_kept"
    CARDS_RESET = "cards_reset"
    CARD_SUSPENDED = "card_suspended"
    CARD_ERROR = "card_error"
    CARD_ERROR_FIXED = "card_error_fixed"
    CARD_ERROR_CLOSED = "card_error_closed"
    # A deck was put in a folder that the person follows: it is in their reviews.
    FOLDER_DECK_ADDED = "folder_deck_added"
    GROUP_INVITED = "group_invited"
    # A teacher now sees the progress of the members: always shown (D-115).
    CLASS_TRACKING_STARTED = "class_tracking_started"
    # Someone who manages my deck made it public (D-71).
    DECK_PUBLISHED = "deck_published"
    # A public deck I added is private again: at once, or in a few days (D-72).
    DECK_PRIVATE = "deck_private"
    DECK_PRIVATE_LATER = "deck_private_later"
    # To whoever reported: the state changed, or an administrator answered (D-73).
    REPORT_UPDATED = "report_updated"
    REPORT_ANSWERED = "report_answered"
    # To the creator of a deck taken out of the catalog, with the reason (D-73).
    CATALOG_REMOVED = "catalog_removed"
    # The role of creator (D-67): offered to me, then what became of my offer.
    TRANSFER_OFFERED = "transfer_offered"
    TRANSFER_ACCEPTED = "transfer_accepted"
    TRANSFER_DECLINED = "transfer_declined"
    TRANSFER_EXPIRED = "transfer_expired"
    TRANSFER_CANCELLED = "transfer_cancelled"
    # Nobody left to ask: the creator keeps the role.
    TRANSFER_ENDED = "transfer_ended"
    # The account that created it was deleted: the role is offered in turn (D-38).
    SUCCESSION_OFFERED = "succession_offered"


TYPES: dict[NotificationKind, NotificationType] = {
    NotificationKind.SHARE_RECEIVED: NotificationType.SHARE,
    NotificationKind.ACCESS_LOST: NotificationType.ACCESS_LOST,
    NotificationKind.DECK_DELETED_LATER: NotificationType.DECK_DELETED,
    NotificationKind.DECK_DELETED: NotificationType.DECK_DELETED,
    NotificationKind.DECK_DELETED_CARDS_KEPT: NotificationType.DECK_DELETED,
    NotificationKind.DECK_KEPT: NotificationType.DECK_DELETED,
    NotificationKind.CARDS_RESET: NotificationType.CARD_FOR_ALL,
    NotificationKind.CARD_SUSPENDED: NotificationType.CARD_FOR_ALL,
    NotificationKind.CARD_ERROR: NotificationType.CARD_ERROR,
    NotificationKind.CARD_ERROR_FIXED: NotificationType.CARD_ERROR,
    NotificationKind.CARD_ERROR_CLOSED: NotificationType.CARD_ERROR,
    NotificationKind.FOLDER_DECK_ADDED: NotificationType.SHARE,
    NotificationKind.GROUP_INVITED: NotificationType.GROUP_INVITATION,
    NotificationKind.CLASS_TRACKING_STARTED: NotificationType.CLASS_TRACKING,
    NotificationKind.DECK_PUBLISHED: NotificationType.DECK_PUBLISHED,
    NotificationKind.DECK_PRIVATE: NotificationType.DECK_PRIVATE,
    NotificationKind.DECK_PRIVATE_LATER: NotificationType.DECK_PRIVATE,
    NotificationKind.REPORT_UPDATED: NotificationType.REPORT,
    NotificationKind.REPORT_ANSWERED: NotificationType.REPORT,
    NotificationKind.CATALOG_REMOVED: NotificationType.CATALOG_REMOVAL,
    NotificationKind.TRANSFER_OFFERED: NotificationType.TRANSFER,
    NotificationKind.TRANSFER_ACCEPTED: NotificationType.TRANSFER,
    NotificationKind.TRANSFER_DECLINED: NotificationType.TRANSFER,
    NotificationKind.TRANSFER_EXPIRED: NotificationType.TRANSFER,
    NotificationKind.TRANSFER_CANCELLED: NotificationType.TRANSFER,
    NotificationKind.TRANSFER_ENDED: NotificationType.TRANSFER,
    NotificationKind.SUCCESSION_OFFERED: NotificationType.TRANSFER,
}
