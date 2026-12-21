"""Writes an Anki package (.apkg) in the old format, `collection.anki21` without compression,
with the standard library only (D-25, D-91). Content only: the progress stays here, since our
FSRS and Anki's need not share their parameters. To be checked by importing it into Anki."""

import hashlib
import html
import json
import re
import secrets
import sqlite3
import tempfile
import zipfile
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from learning_app_api.domain.cards.content import Content, Kind, parts_of

# Anki numbers its objects from a time in milliseconds; any fixed values do for a new file.
BASIC_ID, REVERSED_ID, CLOZE_ID = 1_700_000_000_001, 1_700_000_000_002, 1_700_000_000_003
DECK_ID = 1_700_000_000_100
DEFAULT_DECK = 1
SCHEMA = 11
CSS = ".card { font-family: arial; font-size: 20px; text-align: center; }"
BOLD = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
ITALIC = re.compile(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", re.DOTALL)
CODE = re.compile(r"`([^`]+)`")
HIGHLIGHT = re.compile(r"==(.+?)==", re.DOTALL)

SCHEMA_11 = """
CREATE TABLE col (
    id integer PRIMARY KEY, crt integer NOT NULL, mod integer NOT NULL, scm integer NOT NULL,
    ver integer NOT NULL, dty integer NOT NULL, usn integer NOT NULL, ls integer NOT NULL,
    conf text NOT NULL, models text NOT NULL, decks text NOT NULL, dconf text NOT NULL,
    tags text NOT NULL
);
CREATE TABLE notes (
    id integer PRIMARY KEY, guid text NOT NULL, mid integer NOT NULL, mod integer NOT NULL,
    usn integer NOT NULL, tags text NOT NULL, flds text NOT NULL, sfld integer NOT NULL,
    csum integer NOT NULL, flags integer NOT NULL, data text NOT NULL
);
CREATE TABLE cards (
    id integer PRIMARY KEY, nid integer NOT NULL, did integer NOT NULL, ord integer NOT NULL,
    mod integer NOT NULL, usn integer NOT NULL, type integer NOT NULL, queue integer NOT NULL,
    due integer NOT NULL, ivl integer NOT NULL, factor integer NOT NULL, reps integer NOT NULL,
    lapses integer NOT NULL, left integer NOT NULL, odue integer NOT NULL,
    odid integer NOT NULL, flags integer NOT NULL, data text NOT NULL
);
CREATE TABLE revlog (
    id integer PRIMARY KEY, cid integer NOT NULL, usn integer NOT NULL, ease integer NOT NULL,
    ivl integer NOT NULL, lastIvl integer NOT NULL, factor integer NOT NULL,
    time integer NOT NULL, type integer NOT NULL
);
CREATE TABLE graves (usn integer NOT NULL, oid integer NOT NULL, type integer NOT NULL);
CREATE INDEX ix_notes_usn ON notes (usn);
CREATE INDEX ix_cards_usn ON cards (usn);
CREATE INDEX ix_revlog_usn ON revlog (usn);
CREATE INDEX ix_cards_nid ON cards (nid);
CREATE INDEX ix_cards_sched ON cards (did, queue, due);
CREATE INDEX ix_revlog_cid ON revlog (cid);
CREATE INDEX ix_notes_csum ON notes (csum);
"""


@dataclass(frozen=True)
class ExportedCard:
    content: Content
    # Become Anki tags: a space separates them there.
    labels: tuple[str, ...] = ()


def write_anki(deck_name: str, cards: list[ExportedCard], *, now_seconds: int) -> bytes:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "collection.anki21"
        connection = sqlite3.connect(path)
        try:
            connection.executescript(SCHEMA_11)
            _collection(connection, deck_name, cards, now_seconds)
            connection.commit()
        finally:
            connection.close()
        data = path.read_bytes()
    out = BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr("collection.anki21", data)
        package.writestr("media", "{}")
    return out.getvalue()


def to_html(markdown: str) -> str:
    """The few marks a card uses; everything else stays text."""
    text = html.escape(markdown, quote=False)
    text = CODE.sub(r"<code>\1</code>", text)
    text = BOLD.sub(r"<b>\1</b>", text)
    text = ITALIC.sub(r"<i>\1</i>", text)
    text = HIGHLIGHT.sub(r"<mark>\1</mark>", text)
    return text.replace("\n", "<br>")


def _collection(
    connection: sqlite3.Connection, deck_name: str, cards: list[ExportedCard], now: int
) -> None:
    millis = now * 1000
    tags = sorted({_tag(label) for card in cards for label in card.labels})
    connection.execute(
        "INSERT INTO col VALUES (1, ?, ?, ?, ?, 0, 0, 0, ?, ?, ?, ?, ?)",
        (
            now,
            millis,
            millis,
            SCHEMA,
            json.dumps({"curDeck": DECK_ID, "nextPos": len(cards) + 1, "schedVer": 2}),
            json.dumps(_models(now)),
            json.dumps(_decks(deck_name, now)),
            json.dumps({"1": _deck_options(now)}),
            json.dumps({tag: 0 for tag in tags}),
        ),
    )
    card_id = millis + 10_000_000
    for position, card in enumerate(cards, start=1):
        note_id = millis + position
        content = card.content
        model = {Kind.ONE_WAY: BASIC_ID, Kind.BOTH_WAYS: REVERSED_ID, Kind.CLOZE: CLOZE_ID}
        fields = [to_html(content.front), to_html(content.back)]
        connection.execute(
            "INSERT INTO notes VALUES (?, ?, ?, ?, 0, ?, ?, ?, ?, 0, '')",
            (
                note_id,
                secrets.token_urlsafe(8),
                model[content.kind],
                now,
                f" {' '.join(_tag(label) for label in card.labels)} " if card.labels else "",
                "\x1f".join(fields),
                fields[0],
                _checksum(fields[0]),
            ),
        )
        for ordinal in _ordinals(content):
            card_id += 1
            connection.execute(
                "INSERT INTO cards VALUES (?, ?, ?, ?, ?, 0, 0, 0, ?, 0, 0, 0, 0, 0, 0, 0, 0, '')",
                (card_id, note_id, DECK_ID, ordinal, now, position),
            )


def _ordinals(content: Content) -> list[int]:
    if content.kind is Kind.CLOZE:
        return [int(part[1:]) - 1 for part in parts_of(content.kind, content.front)]
    return [0, 1] if content.kind is Kind.BOTH_WAYS else [0]


def _tag(label: str) -> str:
    return "_".join(label.split())


def _checksum(field: str) -> int:
    stripped = re.sub(r"<[^>]*>", "", field)
    return int(hashlib.sha1(stripped.encode(), usedforsecurity=False).hexdigest()[:8], 16)


def _field(name: str, ordinal: int) -> dict[str, object]:
    return {
        "name": name,
        "ord": ordinal,
        "sticky": False,
        "rtl": False,
        "font": "Arial",
        "size": 20,
        "media": [],
    }


def _template(name: str, ordinal: int, question: str, answer: str) -> dict[str, object]:
    return {
        "name": name,
        "ord": ordinal,
        "qfmt": question,
        "afmt": answer,
        "bqfmt": "",
        "bafmt": "",
        "did": None,
        "bfont": "",
        "bsize": 0,
    }


def _model(id_: int, name: str, kind: int, fields: list[str], templates: list, now: int):
    return {
        "id": id_,
        "name": name,
        "type": kind,
        "mod": now,
        "usn": 0,
        "sortf": 0,
        "did": DECK_ID,
        "tmpls": templates,
        "flds": [_field(field, n) for n, field in enumerate(fields)],
        "css": CSS,
        "latexPre": "",
        "latexPost": "",
        "latexsvg": False,
        "req": [[n, "any", [n]] for n in range(len(templates))] if kind == 0 else [],
        "tags": [],
        "vers": [],
    }


def _models(now: int) -> dict[str, object]:
    answer = "{{FrontSide}}<hr id=answer>"
    models = [
        _model(
            BASIC_ID,
            "Basic",
            0,
            ["Front", "Back"],
            [_template("Card 1", 0, "{{Front}}", answer + "{{Back}}")],
            now,
        ),
        _model(
            REVERSED_ID,
            "Basic (and reversed card)",
            0,
            ["Front", "Back"],
            [
                _template("Card 1", 0, "{{Front}}", answer + "{{Back}}"),
                _template("Card 2", 1, "{{Back}}", answer + "{{Front}}"),
            ],
            now,
        ),
        _model(
            CLOZE_ID,
            "Cloze",
            1,
            ["Text", "Back Extra"],
            [_template("Cloze", 0, "{{cloze:Text}}", "{{cloze:Text}}<br>{{Back Extra}}")],
            now,
        ),
    ]
    return {str(model["id"]): model for model in models}


def _deck(id_: int, name: str, now: int) -> dict[str, object]:
    return {
        "id": id_,
        "name": name,
        "mod": now,
        "usn": 0,
        "lrnToday": [0, 0],
        "revToday": [0, 0],
        "newToday": [0, 0],
        "timeToday": [0, 0],
        "collapsed": False,
        "browserCollapsed": False,
        "desc": "",
        "dyn": 0,
        "conf": 1,
        "extendNew": 0,
        "extendRev": 0,
    }


def _decks(name: str, now: int) -> dict[str, object]:
    return {
        str(DEFAULT_DECK): _deck(DEFAULT_DECK, "Default", now),
        str(DECK_ID): _deck(DECK_ID, name, now),
    }


def _deck_options(now: int) -> dict[str, object]:
    return {
        "id": 1,
        "name": "Default",
        "mod": now,
        "usn": 0,
        "maxTaken": 60,
        "autoplay": True,
        "timer": 0,
        "replayq": True,
        "dyn": False,
        "new": {
            "delays": [1.0, 10.0],
            "ints": [1, 4, 0],
            "initialFactor": 2500,
            "order": 1,
            "perDay": 20,
        },
        "rev": {"perDay": 200, "ease4": 1.3, "ivlFct": 1.0, "maxIvl": 36500, "hardFactor": 1.2},
        "lapse": {"delays": [10.0], "mult": 0.0, "minInt": 1, "leechFails": 8, "leechAction": 1},
    }
