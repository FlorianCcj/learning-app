"""Names of labels and of public tags. Two names that only differ by capitals, accents or extra
spaces are the same one (D-111)."""

import unicodedata
from collections.abc import Iterable

from learning_app_api.domain.cards.text import TextRefused, clean_line

SEPARATOR = ","


def key_of(name: str) -> str:
    letters = unicodedata.normalize("NFKD", name.casefold())
    return " ".join("".join(c for c in letters if not unicodedata.combining(c)).split())


def split_names(text: str) -> list[str]:
    """Commas, because a name can contain a space."""
    return [name for name in (part.strip() for part in text.split(SEPARATOR)) if name]


def clean_names(names: Iterable[str], *, max_chars: int) -> tuple[list[str], list[str]]:
    """Each name once, as first written; then the ones that cannot be used."""
    kept: dict[str, str] = {}
    refused = []
    for name in names:
        try:
            cleaned = clean_line(name.replace(SEPARATOR, " "), max_chars=max_chars)
        except TextRefused as problem:
            if problem.problem is not problem.problem.EMPTY:
                refused.append(name)
            continue
        kept.setdefault(key_of(cleaned), cleaned)
    return list(kept.values()), refused
