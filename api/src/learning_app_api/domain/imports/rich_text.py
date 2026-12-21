"""Turns the HTML of a card into Markdown. Only what is listed here goes through: the rest of
the markup disappears, scripts included (D-10)."""

import re
from html.parser import HTMLParser

MARKS = {"b": "**", "strong": "**", "i": "*", "em": "*", "code": "`"}
BLOCKS = {"div", "p", "ul", "ol", "tr", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "pre"}
HIDDEN = {"script", "style", "head", "title", "template"}


class _ToMarkdown(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        # Where the parts that are not blank are: `_close` finds the last one at once, whatever
        # the number of blank parts after it (#26).
        self.filled: list[int] = []
        self.hidden = 0

    def _add(self, part: str) -> None:
        if part.strip():
            self.filled.append(len(self.parts))
        self.parts.append(part)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in HIDDEN:
            self.hidden += 1
        elif tag == "br" or tag in BLOCKS:
            self._add("\n")
        elif tag == "li":
            self._add("\n- ")
        elif tag in MARKS:
            self._add(MARKS[tag])

    def handle_endtag(self, tag: str) -> None:
        if tag in HIDDEN:
            self.hidden = max(0, self.hidden - 1)
        elif tag in BLOCKS:
            self._add("\n")
        elif tag in MARKS:
            self._close(MARKS[tag])

    def _close(self, mark: str) -> None:
        if self.filled and self.parts[self.filled[-1]] == mark:
            self.parts[self.filled.pop()] = ""  # nothing was marked
        else:
            self._add(mark)

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self._add(data.replace("\xa0", " "))


def to_markdown(html: str) -> str:
    parser = _ToMarkdown()
    parser.feed(html)
    parser.close()
    text = "".join(parser.parts)
    return re.sub(r"\n{3,}", "\n\n", text).strip()
