"""CA-50, CA-51, CA-97 and CA-98, with the database."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_notifications import kinds

from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.catalog import list_catalog, publish
from learning_app_api.services.context import Conflict, Context, Forbidden, NotFound, Refused
from learning_app_api.services.decks import choose_for_review, read_deck
from learning_app_api.services.reports import (
    Category,
    Decision,
    State,
    allow_republish,
    comment,
    contest,
    list_removals,
    list_reports,
    my_reports,
    read_removal,
    remove_deck,
    report_deck,
    set_state,
)
from learning_app_api.services.transfers import TargetKind, answer, my_offers, offer
from learning_app_api.services.trash import delete_now


@pytest.fixture
def admin(context: Context) -> UUID:
    """Named by the configuration of the tests."""
    return account(context, "admin")


def public_deck(context: Context, creator: UUID) -> UUID:
    deck = new_deck(context, creator, "Analyse")
    publish(context, creator, deck, public_tags=[], language=None, now=NOW)
    return deck


def test_a_removed_deck_cannot_come_back_without_an_administrator(
    context: Context, alice: UUID, sam: UUID, admin: UUID
) -> None:
    """CA-50."""
    deck = public_deck(context, alice)
    choose_for_review(context, sam, deck, True, now=NOW)
    report = report_deck(context, sam, deck, Category.COPYRIGHT, "Copie d'un manuel", now=NOW)
    remove_deck(context, admin, deck, "Droit d'auteur", now=NOW)
    assert list_catalog(context, sam) == []
    with pytest.raises(NotFound):
        read_deck(context, sam, deck, now=NOW)
    assert NotificationKind.CATALOG_REMOVED in kinds(context, alice)
    assert read_removal(context, alice, deck).reason == "Droit d'auteur"
    with pytest.raises(Refused) as refused:
        publish(context, alice, deck, public_tags=[], language=None, now=NOW)
    assert refused.value.code == "republish_needs_admin"
    (mine,) = my_reports(context, sam)
    assert (mine.id, mine.state, mine.decision) == (report, State.DONE, Decision.REMOVED)
    allow_republish(context, admin, deck, now=NOW)
    publish(context, alice, deck, public_tags=[], language=None, now=NOW)


def test_the_creator_never_learns_who_reported_nor_what(
    context: Context, alice: UUID, sam: UUID, admin: UUID
) -> None:
    """CA-50, CA-51, CA-98."""
    deck = public_deck(context, alice)
    report = report_deck(context, sam, deck, Category.OTHER, "Texte du signalement", now=NOW)
    comment(context, sam, report, "Un détail", now=NOW)
    for refused in (
        lambda: list_reports(context, alice, open_only=False),
        lambda: list_removals(context, alice),
        lambda: remove_deck(context, alice, deck, "x", now=NOW),
        lambda: set_state(context, sam, report, State.DONE, now=NOW),
        lambda: allow_republish(context, sam, deck, now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()
    with pytest.raises(NotFound):
        comment(context, alice, report, "Qui ?", now=NOW)
    assert my_reports(context, alice) == []
    remove_deck(context, admin, deck, "Hors sujet", now=NOW)
    seen = repr(read_removal(context, alice, deck)) + repr(kinds(context, alice))
    for hidden in ("sam_k", "Texte du signalement", "Un détail"):
        assert hidden not in seen


def test_my_reports_with_their_state_and_comments(
    context: Context, alice: UUID, sam: UUID, admin: UUID
) -> None:
    """CA-51."""
    deck = public_deck(context, alice)
    report = report_deck(context, sam, deck, Category.ILLEGAL, "Contenu illicite", now=NOW)
    set_state(context, admin, report, State.IN_PROGRESS, now=NOW)
    comment(context, admin, report, "Nous regardons", now=NOW)
    comment(context, sam, report, "Merci", now=NOW)
    (mine,) = my_reports(context, sam)
    assert (mine.text, mine.state) == ("Contenu illicite", State.IN_PROGRESS)
    assert [(c.by_admin, c.text) for c in mine.comments] == [
        (True, "Nous regardons"),
        (False, "Merci"),
    ]
    assert NotificationKind.REPORT_ANSWERED in kinds(context, sam)
    (seen,) = list_reports(context, admin, open_only=True)
    assert (seen.reporter, seen.comments[-1].text) == ("sam_k", "Merci")
    set_state(context, admin, report, State.DONE, now=NOW)
    assert my_reports(context, sam)[0].decision is Decision.KEPT
    assert list_reports(context, admin, open_only=True) == []


def test_contest_once(context: Context, alice: UUID, sam: UUID, admin: UUID) -> None:
    """CA-97."""
    deck = public_deck(context, alice)
    remove_deck(context, admin, deck, "Hors sujet", now=NOW)
    with pytest.raises(NotFound):
        contest(context, sam, deck, "Ce n'est pas mon deck", now=NOW)
    contest(context, alice, deck, "C'est bien un cours de maths", now=NOW)
    with pytest.raises(Conflict) as twice:
        contest(context, alice, deck, "Encore", now=NOW)
    assert twice.value.code == "already_contested"
    (removal,) = list_removals(context, admin)
    assert removal.contest == "C'est bien un cours de maths"


def test_only_a_public_deck_of_someone_else_is_reported(
    context: Context, alice: UUID, sam: UUID
) -> None:
    private = new_deck(context, alice, "Privé")
    with pytest.raises(NotFound):
        report_deck(context, sam, private, Category.OTHER, "x", now=NOW)
    deck = public_deck(context, alice)
    with pytest.raises(Refused):
        report_deck(context, alice, deck, Category.OTHER, "x", now=NOW)
    nina = account(context, "nina")
    assert report_deck(context, nina, deck, Category.OTHER, "x", now=NOW)


def test_an_administrator_never_sees_the_reports_on_a_deck_they_created(
    make_settings, database_url: str, sam: UUID
) -> None:
    """#27, D-73: the creator never learns who reported nor what, even as an administrator;
    another administrator deals with it."""
    two = make_settings(database_url=database_url, admin_google_ids="google-admin,google-other")
    context = Context.open(two)
    admin, other = account(context, "admin"), account(context, "other")
    deck = public_deck(context, admin)
    report = report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)

    assert list_reports(context, admin, open_only=False) == []
    for act in (
        lambda: set_state(context, admin, report, State.IN_PROGRESS, now=NOW),
        lambda: comment(context, admin, report, "Je regarde", now=NOW),
    ):
        with pytest.raises(NotFound):
            act()
    (seen,) = list_reports(context, other, open_only=False)
    assert (seen.id, seen.reporter, seen.text) == (report, "sam_k", "Recopié d'un livre")


def test_once_the_deck_is_deleted_its_creator_still_never_sees_the_reports(
    make_settings, database_url: str, sam: UUID
) -> None:
    """#33, D-151: the report keeps who created the deck, even once the deck is gone."""
    two = make_settings(database_url=database_url, admin_google_ids="google-admin,google-other")
    context = Context.open(two)
    admin, other = account(context, "admin"), account(context, "other")
    deck = public_deck(context, admin)
    report = report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)
    delete_now(context, admin, deck, now=NOW)

    assert list_reports(context, admin, open_only=False) == []
    with pytest.raises(NotFound):
        set_state(context, admin, report, State.IN_PROGRESS, now=NOW)
    (seen,) = list_reports(context, other, open_only=False)
    assert (seen.id, seen.deck_id) == (report, None)


def test_the_report_follows_the_role_of_creator(
    make_settings, database_url: str, alice: UUID, sam: UUID
) -> None:
    """#37, D-151: handed to an administrator, the deck's reports stay hidden from them, even
    once they delete it."""
    two = make_settings(database_url=database_url, admin_google_ids="google-admin,google-other")
    context = Context.open(two)
    admin, other = account(context, "admin"), account(context, "other")
    deck = public_deck(context, alice)
    report = report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)
    offer(context, alice, TargetKind.DECK, deck, "admin", now=NOW)
    (offered,) = my_offers(context, admin, now=NOW)
    answer(context, admin, offered.id, accept=True, now=NOW)
    delete_now(context, admin, deck, now=NOW)

    assert list_reports(context, admin, open_only=False) == []
    with pytest.raises(NotFound):
        set_state(context, admin, report, State.IN_PROGRESS, now=NOW)
    assert [seen.id for seen in list_reports(context, other, open_only=False)] == [report]


@pytest.mark.parametrize("reported", ["before", "after"])
def test_a_deck_handed_over_keeps_its_reports_from_all_who_created_it(
    make_settings, database_url: str, alice: UUID, sam: UUID, reported: str
) -> None:
    """#54, D-73, D-151: whoever had the role of creator, before or after the report."""
    admins = "google-admin,google-second,google-other"
    context = Context.open(make_settings(database_url=database_url, admin_google_ids=admins))
    admin, second = account(context, "admin"), account(context, "second")
    other = account(context, "other")
    deck = public_deck(context, admin)

    def hand_over(giver: UUID, name: str, taker: UUID) -> None:
        offer(context, giver, TargetKind.DECK, deck, name, now=NOW)
        (offered,) = my_offers(context, taker, now=NOW)
        answer(context, taker, offered.id, accept=True, now=NOW)

    def send() -> UUID:
        return report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)

    report = send() if reported == "before" else None
    hand_over(admin, "second", second)
    hand_over(second, "alice_d", alice)
    report = report or send()
    for gone in (False, True):
        if gone:
            delete_now(context, alice, deck, now=NOW)
        for creator in (admin, second):
            assert list_reports(context, creator, open_only=False) == []
            with pytest.raises(NotFound):
                set_state(context, creator, report, State.IN_PROGRESS, now=NOW)
            with pytest.raises(NotFound):
                comment(context, creator, report, "Réponse", now=NOW)
        assert [seen.id for seen in list_reports(context, other, open_only=False)] == [report]


@pytest.mark.parametrize("handed_over", [False, True])
def test_an_administrator_never_moderates_a_deck_they_created(
    make_settings, database_url: str, alice: UUID, sam: UUID, handed_over: bool
) -> None:
    """D-151: neither its removal nor its return, even once handed over. The report stays open for
    another administrator."""
    two = make_settings(database_url=database_url, admin_google_ids="google-admin,google-other")
    context = Context.open(two)
    admin, other = account(context, "admin"), account(context, "other")
    deck = public_deck(context, admin)
    if handed_over:
        offer(context, admin, TargetKind.DECK, deck, "alice_d", now=NOW)
        (offered,) = my_offers(context, alice, now=NOW)
        answer(context, alice, offered.id, accept=True, now=NOW)
    report = report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)

    with pytest.raises(Forbidden):
        remove_deck(context, admin, deck, "Hors sujet", now=NOW)
    assert [seen.id for seen in list_reports(context, other, open_only=True)] == [report]
    remove_deck(context, other, deck, "Hors sujet", now=NOW)
    with pytest.raises(Forbidden):
        allow_republish(context, admin, deck, now=NOW)
    assert not read_removal(context, other, deck).republish_allowed
    allow_republish(context, other, deck, now=NOW)
