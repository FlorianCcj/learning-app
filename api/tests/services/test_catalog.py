"""CA-13, CA-25, CA-54, CA-73, CA-80 and CA-105, with the database."""

from datetime import timedelta
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import tag
from tests.services.test_notifications import kinds
from tests.services.test_selection import cards_in

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.catalog import (
    end_graces,
    list_catalog,
    make_private,
    publish,
    read_publication,
    suggest_tags,
)
from learning_app_api.services.context import AccountRequired, Context, NotFound, Refused
from learning_app_api.services.copies import copy_deck
from learning_app_api.services.decks import choose_for_review, list_decks, read_deck
from learning_app_api.services.review import overview
from learning_app_api.services.sharing import TargetKind, share


def names(found) -> list[str]:
    return sorted(deck.name for deck in found)


def test_anyone_with_an_account_finds_reads_adds_and_copies_a_public_deck(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-13, CA-25."""
    deck = new_deck(context, alice, "Analyse")
    cards_in(context, alice, deck, 2)
    with pytest.raises(NotFound):
        read_deck(context, sam, deck, now=NOW)
    publish(context, alice, deck, public_tags=[], language=None, now=NOW)
    (found,) = list_catalog(context, sam)
    assert (found.name, found.creator, found.card_count) == ("Analyse", "alice_d", 2)
    assert read_deck(context, sam, deck, now=NOW).right is Right.READ
    assert names(list_decks(context, sam)) == []
    assert overview(context, sam, now=NOW).decks == []
    choose_for_review(context, sam, deck, True, now=NOW)
    assert names(list_decks(context, sam)) == ["Analyse"]
    assert [d.name for d in overview(context, sam, now=NOW).decks] == ["Analyse"]
    copy = copy_deck(context, sam, deck, now=NOW)
    assert read_deck(context, sam, copy, now=NOW).right is Right.CREATE


def test_without_an_account_no_catalog(context: Context, alice: UUID, lea: UUID) -> None:
    """CA-54."""
    deck = new_deck(context, alice, "Analyse")
    publish(context, alice, deck, public_tags=[], language=None, now=NOW)
    for refused in (lambda: list_catalog(context, lea), lambda: suggest_tags(context, lea, "")):
        with pytest.raises(AccountRequired):
            refused()
    with pytest.raises(NotFound):
        read_deck(context, lea, deck, now=NOW)
    with pytest.raises(AccountRequired):
        list_catalog(context, None)


def test_private_again_later_or_at_once(context: Context, alice: UUID, sam: UUID) -> None:
    """CA-25: the copies stay; later, those who added it keep it until the date."""
    later, at_once = (
        new_deck(context, alice, "Plus tard"),
        new_deck(context, alice, "Tout de suite"),
    )
    nina = account(context, "nina")
    for deck in (later, at_once):
        publish(context, alice, deck, public_tags=[], language=None, now=NOW)
        choose_for_review(context, sam, deck, True, now=NOW)
    copy = copy_deck(context, nina, later, now=NOW)
    make_private(context, alice, later, later=True, now=NOW)
    make_private(context, alice, at_once, later=False, now=NOW)
    assert list_catalog(context, sam) == []
    assert names(list_decks(context, sam)) == ["Plus tard"]
    with pytest.raises(NotFound):
        read_deck(context, nina, later, now=NOW)
    assert read_deck(context, nina, copy, now=NOW).name == "Plus tard"
    assert NotificationKind.DECK_PRIVATE_LATER in kinds(context, sam)
    assert NotificationKind.DECK_PRIVATE in kinds(context, sam)

    days = context.settings.deck_private_grace_days
    assert end_graces(context, NOW + timedelta(days=days - 1)) == 0
    assert end_graces(context, NOW + timedelta(days=days)) == 1
    assert names(list_decks(context, sam)) == []


def test_public_tags_add_up_and_are_the_same_whatever_the_spelling(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-73, CA-80."""
    maths = new_deck(context, alice, "Fonctions")
    other = new_deck(context, alice, "Géométrie")
    plain = new_deck(context, alice, "Sans rien")
    tag(context, alice, maths, "Mon tri")
    publish(context, alice, maths, public_tags=["Maths", "2nde"], language="fr", now=NOW)
    publish(context, alice, other, public_tags=["maths"], language=None, now=NOW)
    publish(context, alice, plain, public_tags=[], language=None, now=NOW)
    assert names(list_catalog(context, sam, tags=["MATHS", "2nde"])) == ["Fonctions"]
    assert names(list_catalog(context, sam, tags=["Maths"])) == ["Fonctions", "Géométrie"]
    assert names(list_catalog(context, sam, text="geometrie")) == ["Géométrie"]
    assert names(list_catalog(context, sam, text="sans")) == ["Sans rien"]
    assert names(list_catalog(context, sam, language="fr")) == ["Fonctions"]
    (suggestion, *_) = suggest_tags(context, sam, "mat")
    assert (suggestion.name, suggestion.deck_count) == ("Maths", 2)
    assert "Mon tri" not in repr(list_catalog(context, sam))
    with pytest.raises(Refused):
        publish(context, alice, maths, public_tags=["x" * 31], language=None, now=NOW)
    with pytest.raises(Refused):
        publish(context, alice, maths, public_tags=[], language="pas une langue", now=NOW)


def test_prepared_public_tags_are_seen_only_by_who_manages_the_deck(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-105: prepared by an import, the tags wait for the publication."""
    deck = new_deck(context, alice, "Analyse")
    from learning_app_api.store import labels as label_store
    from learning_app_api.store.decks import find_deck

    with context.database.write() as session:
        label_store.replace_public_tags(session, find_deck(session, deck), ["Maths"])
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.EDIT, now=NOW)
    assert read_publication(context, sam, deck).public_tags == []
    assert read_publication(context, alice, deck).public_tags == ["Maths"]
    assert list_catalog(context, sam) == []


def test_publishing_needs_the_right_to_manage(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.EDIT, now=NOW)
    from learning_app_api.services.context import Forbidden

    with pytest.raises(Forbidden):
        publish(context, sam, deck, public_tags=[], language=None, now=NOW)
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.MANAGE, now=NOW)
    publish(context, sam, deck, public_tags=[], language=None, now=NOW)
    assert NotificationKind.DECK_PUBLISHED in kinds(context, alice)
    with pytest.raises(Forbidden):
        make_private(context, account(context, "nina"), deck, later=False, now=NOW)
