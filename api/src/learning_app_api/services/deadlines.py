"""What the daily run does (TAD, section 6). Each feature with a deadline adds its step."""

from collections.abc import Callable
from datetime import datetime

from learning_app_api.services.context import Context
from learning_app_api.services.imports import delete_old_drafts

# Name of the step -> what it does, and how many items it handled. Running twice is harmless.
STEPS: dict[str, Callable[[Context, datetime], int]] = {"import_drafts": delete_old_drafts}


def process_deadlines(context: Context, *, now: datetime) -> dict[str, int]:
    return {name: step(context, now) for name, step in STEPS.items()}
