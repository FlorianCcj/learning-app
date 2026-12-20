"""What the daily run does (TAD, section 6). Each feature with a deadline adds its step."""

from collections.abc import Callable

from learning_app_api.services.context import Context

# Name of the step -> what it does, and how many items it handled. Running twice is harmless.
STEPS: dict[str, Callable[[Context], int]] = {}


def process_deadlines(context: Context) -> dict[str, int]:
    return {name: step(context) for name, step in STEPS.items()}
