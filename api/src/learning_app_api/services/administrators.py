"""The administrators of the instance (D-161, D-166)."""

from datetime import datetime
from uuid import UUID

from learning_app_api.services.context import Context


def become_admin(
    context: Context, person: UUID | None, *, pseudonym: str, code: str, now: datetime
) -> None:
    """With the install code of the configuration, which works once. `pseudonym`: the account that
    the person saw when they typed it."""
