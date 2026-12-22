"""CA-24, CA-26, CA-27, CA-93: what a file becomes, and what it leaves alone."""

from dataclasses import replace
from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import account
from tests.services.conftest import person as new_person
from tests.services.test_decks import NOW, new_deck, rows

from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.decks import add_card, list_cards, list_decks
from learning_app_api.services.imports import (
    ImportedLabels,
    confirm_import,
    delete_old_drafts,
    import_anki,
    preview_import,
    start_import,
)
from learning_app_api.services.review import overview, rate_card

FILE = b"a;b\nc;d\n;vide\n"


def start(context: Context, person: UUID, content: bytes = FILE, name="bio.csv", deck=None, **more):
    options = {"separator": None} | more
    return start_import(
        context, person, content, file_name=name, deck_id=deck, now=NOW, **options
    ).preview


def confirm(context: Context, person: UUID, draft: UUID, *, deck=None, name=None, keep=False):
    return confirm_import(
        context, person, draft, deck_id=deck, deck_name=name, keep_duplicates=keep, now=NOW
    )


def faces(context: Context, person: UUID, deck: UUID) -> list[tuple[str, str]]:
    return [(card.content.front, card.content.back) for card in list_cards(context, person, deck)]


def test_valid_lines_become_cards_of_a_new_deck(context: Context, lea: UUID) -> None:
    preview = start(context, lea)
    assert (preview.deck_name, preview.separator, preview.to_create) == ("bio", ";", 2)
    assert [(note.reason, note.line) for note in preview.notes] == [("front_empty", 3)]
    assert len(list_decks(context, lea)) == 1  # nothing before the confirmation

    report = confirm(context, lea, preview.id, name="Biologie")

    assert (report.deck_name, report.created, report.card_count) == ("Biologie", 2, 2)
    assert report.notes == preview.notes
    assert faces(context, lea, report.deck_id) == [("a", "b"), ("c", "d")]


def test_a_second_file_only_adds(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    mine = add_card(context, lea, deck, front="a", back="b", now=NOW)
    rate_card(context, lea, uuid7(), card_id=mine.id, grade=Grade.GOOD, now=NOW)
    preview = start(context, lea, deck=deck)
    assert (preview.to_create, preview.duplicates) == (1, 1)

    report = confirm(context, lea, preview.id, deck=deck)

    assert (report.created, report.card_count) == (1, 2)
    after = list_cards(context, lea, deck)
    assert (after[0].id, after[0].content.front, after[0].content.back, after[0].started) == (
        mine.id,
        "a",
        "b",
        True,
    )
    assert rows(context, "progress") == 1


def test_the_same_file_twice_adds_nothing(context: Context, lea: UUID) -> None:
    deck = confirm(context, lea, start(context, lea).id, name="Bio").deck_id
    again = start(context, lea, deck=deck)

    assert (again.to_create, again.duplicates) == (0, 2)
    with pytest.raises(Refused, match="import_empty"):
        confirm(context, lea, again.id, deck=deck)
    assert len(faces(context, lea, deck)) == 2

    kept = confirm(context, lea, again.id, deck=deck, keep=True)
    assert (kept.created, kept.card_count) == (2, 4)


def test_confirming_twice_imports_once(context: Context, lea: UUID) -> None:
    draft = start(context, lea).id
    first = confirm(context, lea, draft, name="Bio")

    assert confirm(context, lea, draft, name="Bio") == first
    assert len(list_decks(context, lea)) == 2


def test_nobody_imports_into_the_deck_of_someone_else(
    context: Context, lea: UUID, hugo: UUID
) -> None:
    deck = new_deck(context, lea)
    with pytest.raises(NotFound, match="deck_not_found"):
        start(context, hugo, deck=deck)
    draft = start(context, hugo).id
    with pytest.raises(NotFound, match="deck_not_found"):
        preview_import(context, hugo, draft, deck_id=deck, now=NOW)
    with pytest.raises(NotFound, match="deck_not_found"):
        confirm(context, hugo, draft, deck=deck)
    assert faces(context, lea, deck) == []


def test_nobody_reads_the_file_of_someone_else(context: Context, lea: UUID, hugo: UUID) -> None:
    draft = start(context, lea).id
    for person in (hugo, None):
        with pytest.raises(NotFound, match="import_not_found"):
            preview_import(context, person, draft, deck_id=None, now=NOW)
        with pytest.raises(NotFound, match="import_not_found"):
            confirm(context, person, draft, name="À moi")


def test_a_draft_is_forgotten(context: Context, lea: UUID) -> None:
    old = start(context, lea).id
    later = NOW + timedelta(hours=context.settings.import_draft_hours, seconds=1)
    with pytest.raises(NotFound):
        preview_import(context, lea, old, deck_id=None, now=later)

    assert delete_old_drafts(context, NOW) == 0
    assert delete_old_drafts(context, later) == 1
    start(context, lea)
    start(context, lea)
    assert rows(context, "import_drafts") == 1  # a new file takes the place of the last one


def test_a_converted_file_says_so(context: Context, lea: UUID) -> None:
    preview = start(context, lea, "l'été;summer\nla forêt;the forest\n".encode("cp1252"))

    assert preview.converted
    assert preview.first_cards[0].front == "l'été"


@pytest.mark.parametrize(
    ("content", "name", "code"),
    [
        (b"%PDF-1.7", "cours.pdf", "format_not_supported"),
        (b"a;b", "sans extension", "format_not_supported"),
        (bytes(range(256)) * 4, "image.csv", "encoding_unknown"),
    ],
)
def test_a_file_that_cannot_be_read(context: Context, lea: UUID, content, name, code) -> None:
    with pytest.raises(Refused, match=code):
        start(context, lea, content, name)


def test_the_number_of_cards_is_limited(make_settings, database_url: str) -> None:
    context = Context.open(make_settings(database_url=database_url, import_max_cards=1))
    with pytest.raises(Refused) as refused:
        start_import(context, None, FILE, file_name="a.csv", separator=None, deck_id=None, now=NOW)
    assert (refused.value.code, refused.value.limit) == ("too_many_cards", 1)
    assert rows(context, "users") == 0


def test_another_separator_can_be_chosen(context: Context, lea: UUID) -> None:
    assert start(context, lea, b"a,b;c\n", separator=",").first_cards[0].back == "b;c"
    with pytest.raises(Refused, match="separator_invalid"):
        start(context, lea, separator="ab")


def test_the_name_in_the_file_does_not_rename_an_existing_deck(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea, "Biologie")
    report = confirm(context, lea, start(context, lea, b"#deck:Autre\na;b\n").id, deck=deck)

    assert report.deck_name == "Biologie"
    assert [note.reason for note in report.notes] == ["header_not_applied"]


def test_a_big_import_is_quick(make_settings, database_url: str) -> None:
    context = Context.open(make_settings(database_url=database_url, guest_max_cards=20_000))
    lea = new_person(context)
    content = "\n".join(f"question {n};réponse {n}" for n in range(10_000)).encode()
    deck = confirm(context, lea, start(context, lea, content).id, name="Gros").deck_id

    counts = {deck.id: deck.counts.new for deck in overview(context, lea, now=NOW).decks}
    assert counts[deck] == 10_000


def test_without_anonymous_use_the_file_is_not_read(make_settings, database_url: str) -> None:
    """#26: the person is checked before the file."""
    closed = Context.open(make_settings(database_url=database_url, anonymous_enabled=False))
    with pytest.raises(AccountRequired):
        start_import(
            closed, None, b"%PDF", file_name="a.pdf", separator=None, deck_id=None, now=NOW
        )
    with pytest.raises(AccountRequired):
        import_anki(closed, None, b"not a package", file_name="a.apkg", now=NOW)


def test_the_labels_put_at_once_are_limited(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#50: each label of each card is a line to write, while nobody else can write."""
    alice = account(context, "alice_d")
    monkeypatch.setattr("learning_app_api.services.labels.MAX_PUT", 4)
    labels = ImportedLabels(deck=[], public_tags=[], all_cards=["un", "deux", "trois"])
    draft = start(context, alice).id
    with pytest.raises(Refused) as refused:
        confirm_import(
            context,
            alice,
            draft,
            deck_id=None,
            deck_name="Biologie",
            keep_duplicates=False,
            labels=labels,
            now=NOW,
        )
    assert (refused.value.code, refused.value.limit) == ("too_many_labels", 4)
    assert list_decks(context, alice) == []
    fewer = replace(labels, all_cards=["un", "deux"])
    confirm_import(
        context,
        alice,
        draft,
        deck_id=None,
        deck_name="Biologie",
        keep_duplicates=False,
        labels=fewer,
        now=NOW,
    )
