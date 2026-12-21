"""Reads course notes: `#` names the deck, each `##` is a front, what follows is its back (D-47)."""

import re

from learning_app_api.domain.cards.text import TextRefused, clean_line
from learning_app_api.domain.imports.reading import Limits, Reading, Reason

HEADING = re.compile(r"(#{1,2})[ \t]+(.*)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")


def read_markdown(text: str, *, limits: Limits) -> Reading:
    reading = Reading()
    front: tuple[int, str] | None = None
    back: list[str] = []
    fence = ""

    def close_card() -> None:
        if front:
            reading.add(*front, "\n".join(back), limits)

    for number, line in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        mark = FENCE.match(line)
        found = None if fence else HEADING.fullmatch(line)
        heading = (found[1], _title(found[2])) if found else None
        if mark and (not fence or mark[1].startswith(fence)):
            fence = "" if fence else mark[1]  # `##` inside a block of code is not a title
        if heading and heading[0] == "##":
            close_card()
            front, back = (number, heading[1]), []
        elif heading and not _names_deck(reading, heading[1], limits):
            close_card()
            front = None
            reading.note(Reason.TEXT_OUTSIDE_CARDS, number, line)
        elif heading:
            close_card()
            front = None
        elif front:
            back.append(line)
        elif line.strip():
            reading.note(Reason.TEXT_OUTSIDE_CARDS, number, line)
    close_card()
    return reading


def _names_deck(reading: Reading, title: str, limits: Limits) -> bool:
    """The first title only."""
    if reading.deck_name is not None:
        return False
    try:
        reading.deck_name = clean_line(title, max_chars=limits.name_chars)
    except TextRefused:
        return False
    return True


def _title(text: str) -> str:
    """Without the closing `#`, which follow a space (#26: no regex, whose time could grow with
    the square of the line)."""
    title = text.rstrip(" \t")
    bare = title.rstrip("#")
    return bare.rstrip(" \t") if bare != title and bare[-1:] in (" ", "\t") else title
