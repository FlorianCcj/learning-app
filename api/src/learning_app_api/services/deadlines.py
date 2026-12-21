"""What the daily run does (TAD, section 6). Each feature with a deadline adds its step."""

from collections.abc import Callable
from datetime import datetime

from learning_app_api.services.account_deletion import erase_accounts
from learning_app_api.services.accounts import delete_inactive_guests
from learning_app_api.services.catalog import end_graces
from learning_app_api.services.context import Context
from learning_app_api.services.group_links import delete_old_group_links
from learning_app_api.services.groups import delete_old_group_invitations
from learning_app_api.services.imports import delete_old_drafts
from learning_app_api.services.limits import forget_requests
from learning_app_api.services.notifications import forget_old_notifications
from learning_app_api.services.reading_links import delete_old_links
from learning_app_api.services.reports import delete_old_reports
from learning_app_api.services.review import forget_old_ratings
from learning_app_api.services.selection import erase_deleted_cards
from learning_app_api.services.sessions import delete_old_sessions
from learning_app_api.services.sharing import delete_old_invitations
from learning_app_api.services.transfers import advance_transfers
from learning_app_api.services.trash import erase_deleted_decks

# Name of the step -> what it does, and how many items it handled. Running twice is harmless.
STEPS: dict[str, Callable[[Context, datetime], int]] = {
    "import_drafts": delete_old_drafts,
    "deleted_cards": erase_deleted_cards,
    "deleted_decks": erase_deleted_decks,
    "guests": delete_inactive_guests,
    "sessions": delete_old_sessions,
    "ratings": forget_old_ratings,
    "invitations": delete_old_invitations,
    "group_invitations": delete_old_group_invitations,
    "reading_links": delete_old_links,
    "group_links": delete_old_group_links,
    "private_graces": end_graces,
    "reports": delete_old_reports,
    "transfers": advance_transfers,
    "accounts": erase_accounts,
    "notifications": forget_old_notifications,
    "request_counts": forget_requests,
}


def process_deadlines(context: Context, *, now: datetime) -> dict[str, int]:
    return {name: step(context, now) for name, step in STEPS.items()}
