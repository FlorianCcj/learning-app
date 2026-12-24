"""Turns the refusal of a text into a code, such as `name_too_long`."""

from collections.abc import Callable

from learning_app_api.domain.cards.text import TextRefused
from learning_app_api.services.context import Refused


def accepted(clean: Callable[..., str], field: str, text: str, limit: int) -> str:
    try:
        return clean(text, max_chars=limit)
    except TextRefused as refusal:
        too_long = refusal.problem is refusal.problem.TOO_LONG
        raise Refused(f"{field}_{refusal.problem}", limit=limit if too_long else None) from None
