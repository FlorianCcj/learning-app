"""CA-49, CA-95, CA-104: tags are mine, sort decks and cards, and can be reviewed."""

from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck
from tests.services.test_imports import confirm, start

from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.session import Mode
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.decks import add_card, delete_card, list_cards
from learning_app_api.services.imports import ImportedLabels, confirm_import
from learning_app_api.services.labels import (
    deck_labels,
    delete_label,
    label_card,
    label_deck,
    list_labels,
    read_label,
    rename_label,
)
from learning_app_api.services.review import open_review
from learning_app_api.store import labels as store


def card(context: Context, person: UUID, deck: UUID, front: str) -> UUID:
    return add_card(context, person, deck, front=front, back="R", now=NOW).id


def names(context: Context, person: UUID) -> list[tuple[str, int]]:
    return [(label.name, label.item_count) for label in list_labels(context, person)]


def asked(context: Context, person: UUID, label: UUID) -> list[str]:
    review = open_review(context, person, None, label_id=label, mode=Mode.LEARN, now=NOW)
    assert review.counts.new == len(review.cards)
    return [found.faces.question for found in review.cards]


def test_i_review_one_theme(context: Context, lea: UUID) -> None:
    bio, english = new_deck(context, lea, "Bio"), new_deck(context, lea, "Anglais")
    card(context, lea, bio, "ADN")
    cell = card(context, lea, english, "cell")
    card(context, lea, english, "tree")
    label_deck(context, lea, bio, ["Partiel"], now=NOW)
    label_card(context, lea, cell, ["partiel "], now=NOW)

    assert names(context, lea) == [("Partiel", 2)]
    label = list_labels(context, lea)[0].id
    assert asked(context, lea, label) == ["ADN", "cell"]
    content = read_label(context, lea, label, now=NOW)
    assert [deck.name for deck in content.decks] == ["Bio"]
    assert [(found.front, found.deck_name) for found in content.cards] == [("cell", "Anglais")]


def test_a_card_reached_twice_counts_once(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    adn = card(context, lea, deck, "ADN")
    label_deck(context, lea, deck, ["Partiel"], now=NOW)
    label_card(context, lea, adn, ["Partiel"], now=NOW)

    assert asked(context, lea, list_labels(context, lea)[0].id) == ["ADN"]


def test_the_names_given_replace_the_others(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    adn = card(context, lea, deck, "ADN")
    label_deck(context, lea, deck, ["a", "b"], now=NOW)
    label_deck(context, lea, deck, ["B", "c", "c"], now=NOW)
    label_card(context, lea, adn, ["a"], now=NOW)

    on_deck, on_cards, _ = deck_labels(context, lea, deck)
    assert sorted(label.name for label in on_deck) == ["b", "c"]
    assert on_cards == {adn: ["a"]}
    delete_card(context, lea, adn, now=NOW)
    assert names(context, lea) == [("a", 0), ("b", 1), ("c", 1)]


def test_renaming_and_deleting_leaves_decks_alone(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    label_deck(context, lea, deck, ["a", "b"], now=NOW)
    first = list_labels(context, lea)[0].id
    with pytest.raises(Refused, match="label_exists"):
        rename_label(context, lea, first, " B")
    rename_label(context, lea, first, "A")
    assert names(context, lea) == [("A", 1), ("b", 1)]

    delete_label(context, lea, first, now=NOW)
    assert names(context, lea) == [("b", 1)]
    assert list_cards(context, lea, deck) == []


def test_tags_are_mine_only(context: Context, lea: UUID, hugo: UUID) -> None:
    deck = new_deck(context, lea)
    adn = card(context, lea, deck, "ADN")
    label_deck(context, lea, deck, ["Secret"], now=NOW)
    label = list_labels(context, lea)[0].id

    assert list_labels(context, hugo) == list_labels(context, None) == []
    for who in (hugo, None):
        for action, code in (
            (lambda who: read_label(context, who, label, now=NOW), "label_not_found"),
            (lambda who: rename_label(context, who, label, "x"), "label_not_found"),
            (lambda who: delete_label(context, who, label, now=NOW), "label_not_found"),
            (
                lambda who: open_review(context, who, None, label_id=label, now=NOW),
                "label_not_found",
            ),
            (lambda who: label_deck(context, who, deck, ["x"], now=NOW), "deck_not_found"),
            (lambda who: label_card(context, who, adn, ["x"], now=NOW), "card_not_found"),
            (lambda who: deck_labels(context, who, deck), "deck_not_found"),
        ):
            with pytest.raises(NotFound, match=code):
                action(who)
    assert names(context, lea) == [("Secret", 1)]


def test_a_label_too_long_changes_nothing(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    with pytest.raises(Refused, match="label_too_long"):
        label_deck(context, lea, deck, ["ok", "x" * 51], now=NOW)
    assert names(context, lea) == []


FILE = """#deck:Capitales
#deck labels:à compléter
#public tags:Géographie
#tags:voyage
Italie;Rome;europe sud
Suisse;Berne;europe
""".encode()


def test_the_labels_of_a_file_are_proposed_then_set(context: Context, lea: UUID) -> None:
    preview = start(context, lea, FILE)
    assert preview.labels == ImportedLabels(["à compléter"], ["Géographie"], ["voyage"])
    assert preview.card_labels == ["europe", "sud"]

    report = confirm_import(
        context,
        lea,
        preview.id,
        deck_id=None,
        deck_name="Capitales",
        keep_duplicates=False,
        labels=ImportedLabels(["à revoir"], ["Géo"], ["voyage", "Europe"]),
        now=NOW,
    )

    on_deck, on_cards, _ = deck_labels(context, lea, report.deck_id)
    assert [label.name for label in on_deck] == ["à revoir"]
    assert sorted(map(len, on_cards.values())) == [2, 3]
    assert names(context, lea) == [("à revoir", 1), ("Europe", 2), ("sud", 1), ("voyage", 2)]
    with context.database.read() as session:
        assert store.public_tags_of(session, _deck(session, report.deck_id)) == ["Géo"]


def _deck(session, deck_id: UUID):
    from learning_app_api.store.decks import find_deck

    return find_deck(session, deck_id)


def test_an_existing_deck_keeps_its_own_labels(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    report = confirm(context, lea, start(context, lea, FILE, deck=deck).id, deck=deck)

    assert deck_labels(context, lea, deck)[0] == []
    assert [(note.reason, note.text) for note in report.notes] == [
        ("header_not_applied", "Capitales, à compléter, Géographie")
    ]


@pytest.mark.parametrize(
    ("labels", "code"),
    [
        (ImportedLabels(deck=["x" * 51]), "label_too_long"),
        (ImportedLabels(all_cards=["x" * 51]), "label_too_long"),
        (ImportedLabels(public_tags=["x" * 31]), "public_tag_too_long"),
        (ImportedLabels(public_tags=list("abcdef")), "too_many_public_tags"),
    ],
)
def test_labels_typed_on_screen_have_the_same_limits(
    context: Context, lea: UUID, labels, code
) -> None:
    draft = start(context, lea, FILE).id
    with pytest.raises(Refused, match=code):
        confirm_import(
            context,
            lea,
            draft,
            deck_id=None,
            deck_name="x",
            keep_duplicates=False,
            labels=labels,
            now=NOW,
        )
    assert names(context, lea) == []


def test_a_cloze_card_under_a_label_gives_each_of_its_parts(context: Context, lea: UUID) -> None:
    deck = new_deck(context, lea)
    text = "{{c1::a}} {{c2::b}}"
    cloze = add_card(context, lea, deck, kind=Kind.CLOZE, front=text, back="", now=NOW).id
    label_card(context, lea, cloze, ["x"], now=NOW)

    assert asked(context, lea, list_labels(context, lea)[0].id) == ["[…] b", "a […]"]
    with pytest.raises(NotFound):
        open_review(context, lea, None, label_id=uuid7(), now=NOW)
