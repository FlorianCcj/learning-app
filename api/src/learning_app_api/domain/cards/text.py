"""Cleans what a person types. Markup is kept as typed: the site shows it without running it."""

import unicodedata
from enum import StrEnum


class TextProblem(StrEnum):
    EMPTY = "empty"
    TOO_LONG = "too_long"


class TextRefused(ValueError):
    def __init__(self, problem: TextProblem) -> None:
        super().__init__(problem)
        self.problem = problem


def clean_line(text: str, *, max_chars: int) -> str:
    """A name: one line, single spaces."""
    return _checked(" ".join(_visible(text).split()), max_chars)


def clean_text(text: str, *, max_chars: int) -> str:
    """The face of a card: lines and indentation are part of it."""
    return _checked(_visible(text).strip(), max_chars)


def _visible(text: str) -> str:
    unix_lines = text.replace("\r\n", "\n").replace("\r", "\n")
    return "".join(char for char in unix_lines if char in "\n\t" or not _is_control(char))


def _is_control(char: str) -> bool:
    return unicodedata.category(char) == "Cc"


def _checked(text: str, max_chars: int) -> str:
    if not text:
        raise TextRefused(TextProblem.EMPTY)
    if len(text) > max_chars:
        raise TextRefused(TextProblem.TOO_LONG)
    return text
