"""CA-28 and CA-54, with the database."""

from types import SimpleNamespace
from uuid import UUID

import pytest
from sqlalchemy import func, select
from tests.anki_files import BASIC, CLOZE, OCCLUSION, Note, apkg
from tests.services.conftest import NOW
from tests.services.test_folders import folder

from learning_app_api.domain.imports.anki import AnkiRefused
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.decks import list_cards, list_decks
from learning_app_api.services.imports import import_anki
from learning_app_api.services.labels import list_labels
from learning_app_api.store.tables import ImportDraft

PACKAGE = apkg(
    [BASIC, CLOZE],
    {1: "Default", 10: "Langues", 11: "Langues::Allemand"},
    [
        Note(BASIC.id, ["Hund", "chien"], 11, tags="animaux"),
        Note(CLOZE.id, ["{{c1::Berlin}} est la capitale", "Depuis 1990"], 10),
        Note(BASIC.id, ['Katze <img src="chat.jpg">', "chat"], 11),
    ],
)


def test_without_an_account_the_decks_arrive_and_the_file_is_not_kept(context: Context) -> None:
    """CA-54."""
    report = import_anki(context, None, PACKAGE, file_name="langues.apkg", now=NOW)
    assert report.new_session
    assert [(deck.name, deck.created) for deck in report.decks] == [
        ("Langues::Allemand", 2),
        ("Langues", 1),
    ]
    assert [note.reason for note in report.notes] == ["media_left_out"]
    with context.database.read() as session:
        assert session.scalar(select(func.count()).select_from(ImportDraft)) == 0


def test_into_new_decks_with_their_labels(context: Context, alice: UUID) -> None:
    """CA-28."""
    report = import_anki(context, alice, PACKAGE, file_name="langues.apkg", now=NOW)
    decks = {deck.name: deck.id for deck in list_decks(context, alice)}
    german = decks["Langues::Allemand"]
    assert german == report.decks[0].id
    assert [card.content.front for card in list_cards(context, alice, german)] == ["Hund", "Katze"]
    (cloze,) = list_cards(context, alice, decks["Langues"])
    assert (cloze.content.kind, cloze.content.back) == ("cloze", "Depuis 1990")
    assert "animaux" in [label.name for label in list_labels(context, alice)]


def test_refused_files(context: Context, alice: UUID) -> None:
    for content, name, code in (
        (PACKAGE, "sauvegarde.colpkg", "anki_collection_package"),
        (b"zip?", "x.apkg", "anki_unreadable"),
        (apkg([BASIC], {1: "Default"}, []), "vide.apkg", "import_empty"),
    ):
        with pytest.raises(Refused) as refused:
            import_anki(context, alice, content, file_name=name, now=NOW)
        assert refused.value.code == code


def test_a_package_too_slow_to_read_says_so_with_the_time_given(
    make_settings, database_url: str, alice: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#26: the person learns why, and how many seconds the reading had."""
    context = Context.open(make_settings(database_url=database_url, import_max_seconds=7))

    def too_slow(content: bytes, *, unpacked_max: int, max_seconds: float, max_cards: int) -> None:
        assert max_seconds == 7
        raise AnkiRefused("anki_too_slow")

    monkeypatch.setattr("learning_app_api.services.imports.open_collection", too_slow)
    with pytest.raises(Refused) as refused:
        import_anki(context, alice, PACKAGE, file_name="lent.apkg", now=NOW)
    assert (refused.value.code, refused.value.limit) == ("anki_too_slow", 7)


def test_too_many_notes_say_how_many_cards_are_allowed(
    make_settings, database_url: str, alice: UUID
) -> None:
    """#31, #40: the notes are counted before they are read. Here, one card only would come in,
    under the limit: the two image occlusions are left out once read. Counted after, it would
    pass."""
    context = Context.open(make_settings(database_url=database_url, import_max_cards=1))
    hidden = Note(OCCLUSION.id, ["{{c1::image-occlusion:rect:left=.1}}", ""], 1)
    package = apkg(
        [BASIC, OCCLUSION], {1: "Default"}, [Note(BASIC.id, ["a", "b"], 1), hidden, hidden]
    )
    with pytest.raises(Refused) as refused:
        import_anki(context, alice, package, file_name="masques.apkg", now=NOW)
    assert (refused.value.code, refused.value.limit) == ("too_many_cards", 1)


def test_the_time_given_covers_the_conversion_of_the_notes(
    make_settings, database_url: str, alice: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#47: one deadline for the whole reading, not only for the queries."""
    context = Context.open(make_settings(database_url=database_url, import_max_seconds=7))
    ticks = iter([0, 8])
    clock = SimpleNamespace(monotonic=lambda: next(ticks))
    monkeypatch.setattr("learning_app_api.services.imports.time", clock)
    with pytest.raises(Refused, match="anki_too_slow"):
        import_anki(context, alice, PACKAGE, file_name="lent.apkg", now=NOW)


def test_the_labels_of_all_the_decks_count_together(
    context: Context, alice: UUID, sam: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#50: one import is one write, however many decks its cards go to."""
    monkeypatch.setattr("learning_app_api.services.labels.MAX_PUT", 5)
    names = {1: "Un", 2: "Deux"}
    notes = [Note(BASIC.id, [f"recto {deck}", "verso"], deck, tags="Maths b c") for deck in names]
    package = apkg([BASIC], names, notes)
    with pytest.raises(Refused) as refused:
        import_anki(context, alice, package, file_name="a.apkg", now=NOW)
    assert (refused.value.code, refused.value.limit) == ("too_many_labels", 5)
    assert list_decks(context, alice) == []

    # The name of one of my folders is left out, so it does not count: 4 are left.
    folder(context, alice, "sam_k")
    report = import_anki(context, alice, package, file_name="a.apkg", now=NOW)
    assert [deck.name for deck in report.decks] == ["Un", "Deux"]
