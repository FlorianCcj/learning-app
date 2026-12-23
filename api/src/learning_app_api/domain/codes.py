"""Codes to type by hand: short to enter a group in class (TAD, section 7), longer to open one's
account (D-165)."""

from collections.abc import Callable

# Without 0, O, 1, I and L, easy to mistake.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
# 31 ** 8: more than 800 billion codes.
GROUP_LENGTH = 8
# About 79 bits. Not a setting: it would only serve to weaken it.
RECOVERY_LENGTH = 16
SHOWN_TOGETHER = 4


def new_code(choice: Callable[[str], str], length: int) -> str:
    """`choice`: picks one letter of the alphabet; a strong random one, given by the caller."""
    return "".join(choice(ALPHABET) for _ in range(length))


def read_code(text: str, length: int) -> str | None:
    """What was typed, without spaces, dashes or case. None: it cannot be a code."""
    code = "".join(char for char in text.upper() if char not in " -\t")
    if len(code) != length or any(char not in ALPHABET for char in code):
        return None
    return code


def shown(code: str) -> str:
    """In groups of four, easier to read on a board or on paper."""
    return "-".join(
        code[start : start + SHOWN_TOGETHER] for start in range(0, len(code), SHOWN_TOGETHER)
    )
