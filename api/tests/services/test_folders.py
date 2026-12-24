"""CA-31 to CA-33, CA-35, CA-36 and CA-106, with the database."""

from datetime import timedelta
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_delegation import access_of
from tests.services.test_imports import start
from tests.services.test_notifications import kinds
from tests.services.test_selection import cards_in
from tests.services.test_sharing import give, shared_deck

from learning_app_api.domain.access.right import Origin, Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.imports.reading import Reason
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.session import Mode
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.decks import (
    choose_for_review,
    edit_card,
    list_cards,
    list_decks,
    read_deck,
)
from learning_app_api.services.folders import follow, list_folders, put_in, stop_sharing, take_out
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
from learning_app_api.services.reading_links import create_link, open_link
from learning_app_api.services.review import open_review, overview, suspend_for_all
from learning_app_api.services.sharing import (
    TargetKind,
    delete_old_invitations,
    list_accesses,
    revoke,
    share,
)

LABEL = TargetKind.LABEL


def tag(context: Context, person: UUID, deck: UUID, name: str = "Maths") -> UUID:
    label_deck(context, person, deck, [name], now=NOW)
    return next(label.id for label in list_labels(context, person) if label.name == name)


def folder(context: Context, person: UUID, to: str, right: Right = Right.READ) -> tuple[UUID, UUID]:
    """With one deck, "Analyse"."""
    deck = new_deck(context, person, "Analyse")
    cards_in(context, person, deck, 1)
    label = tag(context, person, deck)
    share(context, person, LABEL, label, to, right, now=NOW)
    return label, deck


def decks_in(context: Context, person: UUID, label: UUID) -> list[str]:
    return [deck.name for deck in read_label(context, person, label, now=NOW).decks]


def test_a_tag_is_seen_by_nobody_else(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.OWN)
    label = tag(context, sam, deck, "à revoir")
    label_card(context, sam, card, ["à revoir"], now=NOW)
    for person in (alice, account(context, "nina")):
        assert list_labels(context, person) == list_folders(context, person) == []
        with pytest.raises(NotFound):
            read_label(context, person, label, now=NOW)
    assert deck_labels(context, alice, deck) == ([], {}, [])


def test_a_shared_tag_is_a_folder_that_gives_access(
    context: Context, alice: UUID, sam: UUID
) -> None:
    label, deck = folder(context, alice, "sam_k", Right.OWN)
    mine = tag(context, sam, new_deck(context, sam, "Mien"))

    (seen,) = list_folders(context, sam)
    (on_deck,) = deck_labels(context, sam, deck)[2]
    assert (on_deck.name, on_deck.creator) == ("Maths", "alice_d")
    assert (seen.id, seen.name, seen.creator, seen.right) == (label, "Maths", "alice_d", Right.OWN)
    assert (seen.item_count, seen.persons) == (1, 1)
    assert [found.id for found in list_labels(context, sam)] == [mine]
    assert list_labels(context, alice) == []
    assert list_folders(context, alice)[0].creator is None
    # At most the right to edit what is inside (D-70).
    assert read_deck(context, sam, deck, now=NOW).right is Right.EDIT
    content = read_label(context, sam, label, now=NOW)
    assert (content.creator, content.shared, content.added_by) == ("alice_d", True, {})
    assert open_review(context, sam, None, label_id=label, mode=Mode.LEARN, now=NOW).counts.new == 1
    assert kinds(context, sam) == [NotificationKind.SHARE_RECEIVED]


def test_what_i_do_not_manage_keeps_a_tag_from_being_shared(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.EDIT)
    account(context, "nina")
    label = tag(context, sam, deck)
    with pytest.raises(Refused, match="label_holds_others"):
        share(context, sam, LABEL, label, "nina", Right.READ, now=NOW)
    (found,) = read_label(context, sam, label, now=NOW).decks
    assert (found.name, found.right) == ("Biologie", Right.EDIT)
    take_out(context, sam, label, deck_id=deck)
    share(context, sam, LABEL, label, "nina", Right.READ, now=NOW)


def test_a_deck_i_lost_is_not_shared_by_my_tag(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.MANAGE)
    nina = account(context, "nina")
    label = tag(context, sam, deck)
    label_card(context, sam, card, ["Maths"], now=NOW)
    revoke(context, alice, access_of(context, alice, deck, "sam_k"), now=NOW)
    share(context, sam, LABEL, label, "nina", Right.READ, now=NOW)
    for person in (sam, nina):
        assert deck not in [found.id for found in list_decks(context, person)]
        with pytest.raises(NotFound):
            list_cards(context, person, deck)


def test_filing_needs_to_manage_the_deck_and_edit_the_folder(
    context: Context, alice: UUID, sam: UUID
) -> None:
    label, deck = folder(context, alice, "sam_k", Right.EDIT)
    nina = account(context, "nina")
    share(context, alice, LABEL, label, "nina", Right.READ, now=NOW)
    english, _ = shared_deck(context, alice, "sam_k", Right.EDIT)
    with pytest.raises(Forbidden):
        put_in(context, sam, label, deck_id=english, now=NOW)
    with pytest.raises(Forbidden):
        put_in(context, nina, label, deck_id=new_deck(context, nina), now=NOW)
    with pytest.raises(NotFound):
        put_in(context, account(context, "eve"), label, deck_id=deck, now=NOW)
    probas = new_deck(context, sam, "Probas")
    with pytest.raises(NotFound):
        put_in(context, alice, label, deck_id=probas, now=NOW)

    for _ in range(2):
        put_in(context, sam, label, deck_id=probas, now=NOW)
    assert decks_in(context, nina, label) == ["Analyse", "Probas"]
    assert read_label(context, nina, label, now=NOW).added_by == {probas: "sam_k"}
    assert read_deck(context, nina, probas, now=NOW).right is Right.READ
    with pytest.raises(Forbidden):
        take_out(context, nina, label, deck_id=probas)
    take_out(context, alice, label, deck_id=probas)
    with pytest.raises(NotFound):
        read_deck(context, nina, probas, now=NOW)


def test_a_card_filed_alone(context: Context, alice: UUID, sam: UUID) -> None:
    label, _ = folder(context, alice, "sam_k")
    secret = new_deck(context, alice, "Secret")
    (card,) = cards_in(context, alice, secret, 1)
    put_in(context, alice, label, card_id=card, now=NOW)
    (found,) = read_label(context, sam, label, now=NOW).cards
    assert (found.id, found.deck_name, found.can_manage) == (card, None, False)
    take_out(context, alice, label, card_id=card)
    assert read_label(context, sam, label, now=NOW).cards == []


def test_when_the_sharing_stops(context: Context, alice: UUID, sam: UUID) -> None:
    label, deck = folder(context, alice, "sam_k", Right.OWN)
    probas = new_deck(context, sam, "Probas")
    put_in(context, sam, label, deck_id=probas, now=NOW)
    with pytest.raises(Forbidden):
        stop_sharing(context, sam, label, now=NOW)
    stop_sharing(context, alice, label, now=NOW)

    assert list_folders(context, sam) == list_folders(context, alice) == []
    assert [found.id for found in list_labels(context, alice)] == [label]
    assert decks_in(context, alice, label) == ["Analyse"]
    for person, lost in ((sam, deck), (alice, probas)):
        with pytest.raises(NotFound):
            read_deck(context, person, lost, now=NOW)
    assert kinds(context, sam)[0] is NotificationKind.ACCESS_LOST


@pytest.mark.parametrize("by_address", [False, True])
def test_the_last_right_taken_back_also_stops_it(
    context: Context, alice: UUID, sam: UUID, by_address: bool
) -> None:
    label, _ = folder(context, alice, "sam_k", Right.EDIT)
    probas = new_deck(context, sam, "Probas")
    put_in(context, sam, label, deck_id=probas, now=NOW)
    if by_address:
        share(context, alice, LABEL, label, "new@example.com", Right.READ, now=NOW)
    found = list_accesses(context, alice, LABEL, label).entries
    revoke(context, alice, next(e.id for e in found if e.name == "sam_k"), now=NOW)
    if by_address:
        assert decks_in(context, alice, label) == ["Analyse", "Probas"]
        delete_old_invitations(context, NOW + timedelta(days=31))
    assert decks_in(context, alice, label) == ["Analyse"]
    with pytest.raises(NotFound):
        read_deck(context, alice, probas, now=NOW)


def test_a_name_never_files_anything_in_a_folder(context: Context, alice: UUID, sam: UUID) -> None:
    label, _ = folder(context, alice, "sam_k")
    other = new_deck(context, alice, "Autre")
    with pytest.raises(Refused, match="label_is_folder"):
        label_deck(context, alice, other, ["MATHS"], now=NOW)

    preview = start(context, alice, b"#deck labels:maths,2nde\n#tags:Maths\nQ;R")
    assert preview.labels.deck == ["2nde"]
    chosen = ImportedLabels(deck=["maths", "2nde"], all_cards=["Maths"])
    report = confirm_import(
        context,
        alice,
        preview.id,
        deck_id=None,
        deck_name="Bio",
        keep_duplicates=False,
        labels=chosen,
        now=NOW,
    )
    assert (Reason.LABEL_IS_FOLDER, "maths") in [(note.reason, note.text) for note in report.notes]
    assert [found.name for found in deck_labels(context, alice, report.deck_id)[0]] == ["2nde"]
    assert decks_in(context, sam, label) == ["Analyse"]
    with pytest.raises(NotFound):
        read_deck(context, sam, report.deck_id, now=NOW)


def test_renaming_and_deleting_a_folder(context: Context, alice: UUID, sam: UUID) -> None:
    label, deck = folder(context, alice, "sam_k", Right.MANAGE)
    for refused in (
        lambda: rename_label(context, sam, label, "x"),
        lambda: delete_label(context, sam, label, now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()
    rename_label(context, alice, label, "Algèbre")
    assert list_folders(context, sam)[0].name == "Algèbre"
    delete_label(context, alice, label, now=NOW)
    assert list_folders(context, sam) == list_decks(context, sam) == []
    assert read_deck(context, alice, deck, now=NOW)
    assert kinds(context, sam)[0] is NotificationKind.ACCESS_LOST


def test_a_folder_shared_with_an_address(context: Context, alice: UUID) -> None:
    label, deck = folder(context, alice, "nina@example.com")
    nina = account(context, "nina")
    assert read_deck(context, nina, deck, now=NOW)
    assert decks_in(context, nina, label) == ["Analyse"]
    entries = list_accesses(context, alice, LABEL, label).entries
    assert [entry.name for entry in entries] == ["alice_d", "nina"]
    give(context, alice, deck, "nina")


def reviewed(context: Context, person: UUID) -> list[str | None]:
    return [deck.name for deck in overview(context, person, now=NOW).decks]


def test_managing_a_folder_is_not_managing_what_it_holds(
    context: Context, alice: UUID, sam: UUID
) -> None:
    label, deck = folder(context, alice, "sam_k", Right.MANAGE)
    nina = account(context, "nina")
    share(context, sam, LABEL, label, "nina", Right.READ, now=NOW)
    assert decks_in(context, nina, label) == ["Analyse"]
    (card,) = [found.id for found in list_cards(context, sam, deck)]
    other = new_deck(context, alice, "Autre")
    give(context, alice, other, "sam_k", Right.EDIT)
    edit_card(
        context, sam, card, kind=Kind.ONE_WAY, front="a", back="b", new_meaning=False, now=NOW
    )
    for refused in (
        lambda: share(context, sam, TargetKind.DECK, deck, "nina", Right.READ, now=NOW),
        lambda: suspend_for_all(context, sam, card, now=NOW),
        lambda: put_in(context, sam, label, deck_id=other, now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()


def test_a_followed_folder_brings_its_decks_into_my_reviews(
    context: Context, alice: UUID, sam: UUID
) -> None:
    label, _ = folder(context, alice, "sam_k")
    assert reviewed(context, sam) == []
    follow(context, sam, label, True, now=NOW)
    assert read_label(context, sam, label, now=NOW).in_review
    assert reviewed(context, sam) == ["Analyse"]

    probas = new_deck(context, alice, "Probas")
    cards_in(context, alice, probas, 1)
    put_in(context, alice, label, deck_id=probas, now=NOW)
    assert sorted(reviewed(context, sam)) == ["Analyse", "Probas"]
    assert kinds(context, sam)[0] is NotificationKind.FOLDER_DECK_ADDED
    assert read_deck(context, sam, probas, now=NOW).in_review

    choose_for_review(context, sam, probas, False, now=NOW)
    assert reviewed(context, sam) == ["Analyse"]
    follow(context, sam, label, False, now=NOW)
    assert reviewed(context, sam) == []
    with pytest.raises(NotFound):
        follow(context, account(context, "eve"), label, True, now=NOW)


def test_a_folder_i_lost_leaves_my_reviews(context: Context, alice: UUID, sam: UUID) -> None:
    label, _ = folder(context, alice, "sam_k")
    follow(context, sam, label, True, now=NOW)
    stop_sharing(context, alice, label, now=NOW)
    assert reviewed(context, sam) == []
    put_in_again = new_deck(context, alice, "Nouveau")
    label_deck(context, alice, put_in_again, ["Maths"], now=NOW)
    assert kinds(context, sam).count(NotificationKind.FOLDER_DECK_ADDED) == 0


def test_who_reaches_a_card_and_how(context: Context, alice: UUID, sam: UUID) -> None:
    label, deck = folder(context, alice, "sam_k", Right.EDIT)
    account(context, "nina")
    account(context, "hugo")
    give(context, alice, deck, "nina")
    (card,) = [found.id for found in list_cards(context, alice, deck)]
    share(context, alice, TargetKind.CARD, card, "hugo", Right.READ, now=NOW)
    entries = list_accesses(context, alice, TargetKind.CARD, card).entries
    found = {(entry.name, entry.origin, entry.via) for entry in entries}
    assert {
        ("alice_d", Origin.CREATOR, None),
        ("hugo", Origin.DIRECT, None),
        ("nina", Origin.DECK, "Analyse"),
        ("sam_k", Origin.FOLDER, "Maths"),
    } <= found


@pytest.mark.parametrize("alone", [False, True])
def test_who_manages_an_object_takes_it_out_of_a_folder_out_of_reach(
    context: Context, alice: UUID, sam: UUID, alone: bool
) -> None:
    """#44, D-39: managing the object is enough, without seeing the rest of the folder."""
    account(context, "nina_p")
    deck = new_deck(context, alice, "Secret")
    (card,) = cards_in(context, alice, deck, 1)
    kind, target = (TargetKind.CARD, card) if alone else (TargetKind.DECK, deck)
    item = {"card_id": card} if alone else {"deck_id": deck}
    share(context, alice, kind, target, "sam_k", Right.MANAGE, now=NOW)
    label, _ = folder(context, sam, "nina_p")
    put_in(context, sam, label, **item, now=NOW)
    given = list_accesses(context, alice, kind, target).entries
    revoke(context, alice, next(e.id for e in given if e.name == "sam_k" and e.id), now=NOW)

    through = {
        (entry.via, entry.folder_id)
        for entry in list_accesses(context, alice, kind, target).entries
        if entry.origin is Origin.FOLDER
    }
    assert through == {("Maths", label)}
    with pytest.raises(NotFound):
        read_label(context, alice, label, now=NOW)
    take_out(context, alice, label, **item)
    assert [e.name for e in list_accesses(context, alice, kind, target).entries] == ["alice_d"]


def test_a_folder_that_only_a_link_opens_is_shown_to_who_manages_the_deck(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """#44: nobody has a right on it yet, but the link already shows the deck."""
    deck = new_deck(context, alice, "Analyse")
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.OWN, now=NOW)
    label = tag(context, alice, deck)
    create_link(context, alice, LABEL, label, max_uses=5, days=3, now=NOW)
    entries = list_accesses(context, sam, TargetKind.DECK, deck).entries
    assert [entry.folder_id for entry in entries if entry.folder_id] == [label]
    take_out(context, sam, label, deck_id=deck)
    entries = list_accesses(context, sam, TargetKind.DECK, deck).entries
    assert not [entry for entry in entries if entry.folder_id]


def test_nobody_takes_an_object_out_of_the_tag_of_someone_else(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """#44: a tag is seen by nobody else, not even by who manages what it holds."""
    deck = new_deck(context, alice, "Analyse")
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.READ, now=NOW)
    label = tag(context, sam, deck)
    with pytest.raises(NotFound, match="label_not_found"):
        take_out(context, alice, label, deck_id=deck)
    assert decks_in(context, sam, label) == ["Analyse"]


def test_a_folder_out_of_reach_keeps_what_i_do_not_manage(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """#44: reading or editing a deck does not take it out of a folder."""
    nina = account(context, "nina_p")
    label, deck = folder(context, alice, "sam_k")
    share(context, alice, TargetKind.DECK, deck, "nina_p", Right.EDIT, now=NOW)
    with pytest.raises(NotFound, match="label_not_found"):
        take_out(context, nina, label, deck_id=deck)
    assert decks_in(context, sam, label) == ["Analyse"]


def test_when_the_sharing_stops_the_reading_links_stop_too(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """#48, D-97: neither who had opened one nor who comes later reads the folder."""
    label, deck = folder(context, alice, "sam_k")
    nina = account(context, "nina_p")
    link = create_link(context, alice, LABEL, label, max_uses=None, days=30, now=NOW)
    open_link(context, nina, link.token, now=NOW)
    assert read_deck(context, nina, deck, now=NOW).right is Right.READ
    stop_sharing(context, alice, label, now=NOW)

    with pytest.raises(NotFound):
        read_deck(context, nina, deck, now=NOW)
    with pytest.raises(NotFound, match="reading_link_not_found"):
        open_link(context, None, link.token, now=NOW)
    assert list_folders(context, alice) == []
    assert [found.id for found in list_labels(context, alice)] == [label]
