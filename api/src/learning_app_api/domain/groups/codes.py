"""Codes to enter a group: short to type in class, hard to guess (TAD, section 7)."""

from collections.abc import Callable

# Without 0, O, 1, I and L, easy to mistake. 31 ** 8: more than 800 billion codes.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
LENGTH = 8


def new_code(choice: Callable[[str], str]) -> str:
    """`choice`: picks one letter of the alphabet; a strong random one, given by the caller."""
    return "".join(choice(ALPHABET) for _ in range(LENGTH))


def read_code(text: str) -> str | None:
    """What was typed, without spaces, dashes or case. None: it cannot be a code."""
    code = "".join(char for char in text.upper() if char not in " -\t")
    if len(code) != LENGTH or any(char not in ALPHABET for char in code):
        return None
    return code


def shown(code: str) -> str:
    """In two groups of four, easier to read on a board."""
    return f"{code[:4]}-{code[4:]}"
