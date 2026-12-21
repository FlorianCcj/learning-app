"""Builds small Anki packages, in the old format and in the current one, with only the tables
and columns that the reader uses. Not a real Anki file: D-91 asks to check one by hand."""

import json
import sqlite3
import tempfile
import zipfile
from compression import zstd
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from learning_app_api.domain.imports.anki import AnkiCollection
from learning_app_api.domain.imports.anki import NoteType as Shape

CLOZE_TEMPLATE = "{{cloze:Text}}"


@dataclass(frozen=True)
class NoteType:
    id: int
    fields: int
    templates: list[str]
    cloze: bool = False


@dataclass(frozen=True)
class Note:
    type: int
    fields: list[str]
    deck: int
    tags: str = ""
    # The cards Anki made from it, by template.
    cards: tuple[int, ...] = (0,)


BASIC = NoteType(1, 2, ["{{Front}}"])
REVERSED = NoteType(2, 2, ["{{Front}}", "{{Back}}"])
CLOZE = NoteType(3, 2, [CLOZE_TEMPLATE], cloze=True)
CUSTOM = NoteType(4, 4, ["{{A}}", "{{B}}", "{{C}}"])
OCCLUSION = NoteType(5, 5, ['<div id="image-occlusion-container">{{cloze:Occlusion}}</div>'], True)


def apkg(
    types: list[NoteType],
    decks: dict[int, str],
    notes: list[Note],
    *,
    version: str = "latest",
) -> bytes:
    """`version`: latest, legacy_2 or legacy_1."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "collection"
        connection = sqlite3.connect(path)
        # As in Anki, which compares deck names without case.
        connection.create_collation(
            "unicase", lambda a, b: (a.lower() > b.lower()) - (a.lower() < b.lower())
        )
        if version == "latest":
            _latest(connection, types, decks)
        else:
            _legacy(connection, types, decks)
        _notes(connection, notes)
        connection.commit()
        connection.close()
        data = path.read_bytes()
    out = BytesIO()
    with zipfile.ZipFile(out, "w") as package:
        if version == "latest":
            package.writestr("collection.anki21b", zstd.compress(data))
            package.writestr("collection.anki2", b"please update Anki")
            package.writestr("meta", b"\x08\x03")
        else:
            package.writestr(
                "collection.anki21" if version == "legacy_2" else "collection.anki2", data
            )
        package.writestr("media", b"{}")
    return out.getvalue()


def _legacy(connection: sqlite3.Connection, types: list[NoteType], decks: dict[int, str]) -> None:
    connection.execute("CREATE TABLE col (models TEXT, decks TEXT)")
    models = {
        str(t.id): {
            "id": t.id,
            "type": int(t.cloze),
            "flds": [{"name": f"F{n}"} for n in range(t.fields)],
            "tmpls": [{"qfmt": q, "afmt": ""} for q in t.templates],
        }
        for t in types
    }
    named = {str(id_): {"id": id_, "name": name} for id_, name in decks.items()}
    connection.execute("INSERT INTO col VALUES (?, ?)", (json.dumps(models), json.dumps(named)))


def _latest(connection: sqlite3.Connection, types: list[NoteType], decks: dict[int, str]) -> None:
    connection.executescript(
        """
        CREATE TABLE notetypes (id INTEGER PRIMARY KEY, name TEXT, config BLOB);
        CREATE TABLE fields (ntid INTEGER, ord INTEGER, name TEXT);
        CREATE TABLE templates (ntid INTEGER, ord INTEGER, name TEXT, config BLOB);
        CREATE TABLE decks (id INTEGER PRIMARY KEY, name TEXT COLLATE unicase);
        """
    )
    for t in types:
        # NotetypeConfig: field 1, the kind, 1 for cloze.
        connection.execute(
            "INSERT INTO notetypes VALUES (?, ?, ?)", (t.id, "x", b"\x08\x01" if t.cloze else b"")
        )
        for n in range(t.fields):
            connection.execute("INSERT INTO fields VALUES (?, ?, ?)", (t.id, n, f"F{n}"))
        for n, template in enumerate(t.templates):
            text = template.encode()
            # TemplateConfig: field 1, the question format.
            config = b"\x0a" + bytes([len(text)]) + text
            connection.execute("INSERT INTO templates VALUES (?, ?, ?, ?)", (t.id, n, "t", config))
    for id_, name in decks.items():
        connection.execute("INSERT INTO decks VALUES (?, ?)", (id_, name.replace("::", "\x1f")))


def _notes(connection: sqlite3.Connection, notes: list[Note]) -> None:
    connection.executescript(
        """
        CREATE TABLE notes (id INTEGER PRIMARY KEY, mid INTEGER, flds TEXT, tags TEXT);
        CREATE TABLE cards (id INTEGER PRIMARY KEY, nid INTEGER, did INTEGER, ord INTEGER);
        """
    )
    card = 0
    for number, note in enumerate(notes, start=1):
        connection.execute(
            "INSERT INTO notes VALUES (?, ?, ?, ?)",
            (number, note.type, "\x1f".join(note.fields), note.tags),
        )
        for ordinal in note.cards:
            card += 1
            connection.execute(
                "INSERT INTO cards VALUES (?, ?, ?, ?)", (card, number, note.deck, ordinal)
            )


def collection(types: list[NoteType], decks: dict[int, str], notes: list[Note]) -> AnkiCollection:
    """What `apkg` puts in a package, as the store gives it to the domain once read."""
    shapes = {
        kind.id: Shape(
            cloze=kind.cloze,
            fields=kind.fields,
            templates=len(kind.templates),
            occlusion=any("image-occlusion" in template for template in kind.templates),
        )
        for kind in types
    }
    cards = [
        (number, note.deck, ordinal)
        for number, note in enumerate(notes, start=1)
        for ordinal in note.cards
    ]
    rows = [
        (number, note.type, "\x1f".join(note.fields), note.tags)
        for number, note in enumerate(notes, start=1)
    ]
    return AnkiCollection(shapes, dict(decks), cards, rows)


if __name__ == "__main__":
    # Writes the deck used by e2e/tests/anki.spec.ts: `uv run python -m tests.anki_files <path>`.
    import sys

    Path(sys.argv[1]).write_bytes(
        apkg(
            [BASIC, REVERSED, CLOZE],
            {1: "Default", 10: "Langues", 11: "Langues::Allemand"},
            [
                Note(BASIC.id, ["<b>Hund</b>", "chien"], 11, tags="animaux"),
                Note(REVERSED.id, ["Katze", "chat"], 11, cards=(0, 1)),
                Note(CLOZE.id, ["{{c1::Berlin}} est la capitale", "Depuis 1990"], 10),
                Note(BASIC.id, ['<img src="carte.png">', "carte"], 10),
            ],
        )
    )
