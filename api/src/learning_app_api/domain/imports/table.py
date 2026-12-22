"""Reads a CSV or TSV file, with or without header lines (docs/specs/format-import.md)."""

import csv
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from learning_app_api.domain.cards.text import TextRefused, clean_line
from learning_app_api.domain.imports.reading import Limits, Reading, Reason, first_labels
from learning_app_api.domain.imports.rich_text import to_markdown
from learning_app_api.domain.labels.names import clean_names, split_names

NAMED_SEPARATORS = {"comma": ",", "semicolon": ";", "tab": "\t"}
# In order of preference when several fit: a comma is often part of a sentence.
DETECTED = ["\t", ";", ","]
ASIDE = ("deck column", "notetype column", "guid column")
IGNORED = {"columns", "notetype"}
LABELS = {"tags", "public tags", "deck labels"}
LABELS_COLUMN = "tags column"
# Python's reader refuses a cell of more than 131,072 characters by default. Without a limit, how a
# row ends depends only on whether a quote is open, which `_cut` relies on (#45). The size of the
# file is limited, and a card too long is refused later.
csv.field_size_limit(1_000_000_000)


@dataclass(frozen=True)
class Header:
    line: int
    key: str
    value: str


def is_separator(text: str) -> bool:
    return len(text) == 1 and not text.isalnum() and text not in '"\n\r '


def read_table(text: str, *, limits: Limits, separator: str | None = None) -> Reading:
    """`separator` is the choice of the person: it wins over the file."""
    reading = Reading()
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    headers, start = _headers(lines, reading)
    reading.separator = separator or _announced(headers, reading) or _detected(lines[start:])
    rows = list(_rows(lines, start, reading))
    width = max((len(cells) for _, cells in rows), default=0)
    html = _html(headers, reading)
    aside = _aside(headers, width, reading)
    _deck_name(headers, limits, reading)

    labels = _labels_column(headers, width, aside, reading)
    front, back, *unused = [
        column for column in range(max(width, 2) + 3) if column not in {*aside, labels}
    ]
    if any(len(cells) > unused[0] and cells[unused[0]].strip() for _, cells in rows):
        reading.note(Reason.COLUMN_NOT_IMPORTED, start + 1, str(unused[0] + 1))
    _labels(headers, limits, reading)

    convert = to_markdown if html else str
    for line, cells in rows:
        own, too_long = clean_names(_cell(cells, labels).split(), max_chars=limits.label_chars)
        for name in too_long:
            reading.note(Reason.LABEL_TOO_LONG, line, name)
        own = first_labels(own, line, limits, reading.note)
        faces = convert(_cell(cells, front)), convert(_cell(cells, back))
        reading.add(line, *faces, limits, tuple(own))
    reading.notes.sort(key=lambda note: note.line)
    return reading


def _cell(cells: list[str], column: int | None) -> str:
    return cells[column] if column is not None and column < len(cells) else ""


def _headers(lines: list[str], reading: Reading) -> tuple[dict[str, Header], int]:
    """The first lines that start with `#`. A repeated key: the first one counts."""
    headers: dict[str, Header] = {}
    for index, line in enumerate(lines):
        if not line.startswith("#"):
            return headers, index
        key, colon, value = line[1:].partition(":")
        key = " ".join(key.lower().split())
        known = key in {"separator", "html", "deck", LABELS_COLUMN, *LABELS, *ASIDE}
        if not colon:
            reading.note(Reason.COMMENT_LINE, index + 1, line)
        elif key in headers:
            reading.note(Reason.HEADER_INVALID, index + 1, line)
        elif not known:
            reading.note(Reason.HEADER_UNKNOWN, index + 1, line)
        else:
            headers[key] = Header(index + 1, key, value)
    return headers, len(lines)


def _announced(headers: dict[str, Header], reading: Reading) -> str | None:
    header = headers.get("separator")
    if header is None:
        return None
    value = NAMED_SEPARATORS.get(header.value.strip().lower(), header.value.strip(" "))
    if is_separator(value):
        return value
    reading.note(Reason.HEADER_INVALID, header.line, f"separator:{header.value}")
    return None


def _detected(lines: list[str]) -> str:
    """The one that cuts the most lines into the same number of columns, two at least."""

    def fit(separator: str) -> int:
        widths = Counter(
            len(cells) for _, cells in _cut(lines, 0, separator) if cells and len(cells) > 1
        )
        return max(widths.values(), default=0)

    return max(DETECTED, key=fit)


def _rows(lines: list[str], start: int, reading: Reading) -> Iterator[tuple[int, list[str]]]:
    for index, cells in _cut(lines, start, reading.separator or ","):
        if cells is None:
            reading.note(Reason.LINE_UNREADABLE, index + 1, lines[index])
        elif lines[index].startswith("#"):
            reading.note(Reason.COMMENT_LINE, index + 1, lines[index])
        elif any(cell.strip() for cell in cells):
            yield index + 1, cells


def _cut(lines: list[str], start: int, separator: str) -> Iterator[tuple[int, list[str] | None]]:
    """Each row and the index of its first line; None for a row whose quotes are wrong.

    Reading starts again on the line after a wrong one: a forgotten quote must not swallow
    the rest of the file. A quote still open at the start of a line up to `doomed` is known to
    end badly, so no line is read again for each quote before it (#45).
    """
    index, doomed = start, -1

    def rest(place: int) -> Iterator[str]:
        for at in range(place, len(lines)):
            if index < at <= doomed:
                raise csv.Error
            yield lines[at] + "\n"

    while index < len(lines):
        first = index
        reader = csv.reader(rest(first), delimiter=separator, strict=True)
        try:
            for cells in reader:
                yield index, cells
                index = first + reader.line_num
            return
        except csv.Error:
            doomed = max(doomed, first + reader.line_num - 1)
            yield index, None
            index += 1


def _html(headers: dict[str, Header], reading: Reading) -> bool:
    header = headers.get("html")
    if header is None:
        return False
    value = header.value.strip().lower()
    if value not in {"true", "false"}:
        reading.note(Reason.HEADER_INVALID, header.line, f"html:{header.value}")
    return value == "true"


def _deck_name(headers: dict[str, Header], limits: Limits, reading: Reading) -> None:
    if header := headers.get("deck"):
        try:
            reading.deck_name = clean_line(header.value, max_chars=limits.name_chars)
        except TextRefused:
            reading.note(Reason.HEADER_INVALID, header.line, f"deck:{header.value}")


def _labels(headers: dict[str, Header], limits: Limits, reading: Reading) -> None:
    """`tags` are separated by spaces, as in Anki; the two others by commas."""
    reading.labels = _names(headers.get("tags"), str.split, limits, reading)
    reading.deck_labels = _names(headers.get("deck labels"), split_names, limits, reading)
    if header := headers.get("public tags"):
        names, too_long = clean_names(split_names(header.value), max_chars=limits.public_tag_chars)
        reading.public_tags = names[: limits.public_tags]
        for name in [*too_long, *names[limits.public_tags :]]:
            reading.note(Reason.PUBLIC_TAG_LIMIT, header.line, name)


def _names(
    header: Header | None,
    split: Callable[[str], list[str]],
    limits: Limits,
    reading: Reading,
) -> list[str]:
    if header is None:
        return []
    names, too_long = clean_names(split(header.value), max_chars=limits.label_chars)
    for name in too_long:
        reading.note(Reason.LABEL_TOO_LONG, header.line, name)
    return first_labels(names, header.line, limits, reading.note)


def _aside(headers: dict[str, Header], width: int, reading: Reading) -> set[int]:
    columns = set()
    for header in (headers[key] for key in ASIDE if key in headers):
        column = _column(header, width, reading)
        if column is not None:
            columns.add(column)
            reading.note(Reason.COLUMN_NOT_IMPORTED, header.line, str(column + 1))
    return columns


def _labels_column(
    headers: dict[str, Header], width: int, aside: set[int], reading: Reading
) -> int | None:
    if header := headers.get(LABELS_COLUMN):
        column = _column(header, width, reading)
        if column is not None:
            return column
    # By default, the one after the front and the back.
    return [column for column in range(width + len(aside) + 3) if column not in aside][2]


def _column(header: Header, width: int, reading: Reading) -> int | None:
    """Numbered from 1 in the file, from 0 here."""
    value = header.value.strip()
    if value.isascii() and value.isdigit() and 1 <= int(value[:9]) <= width:
        return int(value) - 1
    reading.note(Reason.HEADER_INVALID, header.line, f"{header.key}:{header.value}")
    return None
