"""CA-50, CA-51, CA-97 and CA-98, with the database."""

from collections import Counter
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account, administrator
from tests.services.test_decks import new_deck
from tests.services.test_notifications import kinds, told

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
from learning_app_api.store.tables import Report


@pytest.fixture
def admin(context: Context) -> UUID:
    return administrator(context, "admin")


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


def hand_over(context: Context, deck: UUID, giver: UUID, name: str, taker: UUID) -> None:
    offer(context, giver, TargetKind.DECK, deck, name, now=NOW)
    (offered,) = my_offers(context, taker, now=NOW)
    answer(context, taker, offered.id, accept=True, now=NOW)


def test_an_administrator_handles_a_report_once_their_deck_is_deleted(
    context: Context, alice: UUID, sam: UUID, admin: UUID
) -> None:
    """D-162: a deck they received, then deleted. The report outlives the deck."""
    deck = public_deck(context, alice)
    report = report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)
    hand_over(context, deck, alice, "admin", admin)
    delete_now(context, admin, deck, now=NOW)

    (seen,) = list_reports(context, admin, open_only=True)
    assert (seen.id, seen.deck_id, seen.reporter) == (report, None, "sam_k")
    comment(context, admin, report, "Le deck est supprimé", now=NOW)
    set_state(context, admin, report, State.DONE, now=NOW)
    (mine,) = my_reports(context, sam)
    assert (mine.state, [c.text for c in mine.comments]) == (State.DONE, ["Le deck est supprimé"])


def test_who_is_told_when_an_administrator_handles_a_deck_they_created(
    context: Context, alice: UUID, sam: UUID, admin: UUID
) -> None:
    """D-73, D-162: never told of their own removal. The creator is told of the removal only,
    without who did it."""
    own, given = public_deck(context, admin), public_deck(context, admin)
    hand_over(context, given, admin, "alice_d", alice)
    before = {person: told(context, person) for person in (admin, alice)}

    reports = [
        report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)
        for deck in (own, given)
    ]
    for report in reports:
        comment(context, sam, report, "Un détail", now=NOW)
        comment(context, admin, report, "Nous regardons", now=NOW)
        set_state(context, admin, report, State.IN_PROGRESS, now=NOW)
    # Sent, commented, answered or in progress: nothing says that there is a report.
    assert {person: told(context, person) for person in before} == before
    for deck in (own, given):
        remove_deck(context, admin, deck, "Hors sujet", now=NOW)

    assert told(context, admin) == before[admin]
    (news,) = [shown for shown in told(context, alice) if shown not in before[alice]]
    assert (news.kind, news.actor, news.params) == (
        NotificationKind.CATALOG_REMOVED,
        None,
        {"name": "Analyse"},
    )
    # For each of the two reports: an answer, then in progress, then done.
    assert Counter(kinds(context, sam)) == {
        NotificationKind.REPORT_ANSWERED: 2,
        NotificationKind.REPORT_UPDATED: 4,
    }


def test_the_reports_still_note_who_has_and_had_the_role_of_creator(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """D-145, D-162: only the version before reads these two columns, if we go back to it."""
    nina, hugo = account(context, "nina"), account(context, "hugo")
    deck = public_deck(context, alice)

    def send() -> UUID:
        return report_deck(context, sam, deck, Category.OTHER, "Recopié d'un livre", now=NOW)

    before = send()
    hand_over(context, deck, alice, "nina", nina)
    hand_over(context, deck, nina, "hugo", hugo)
    after = send()
    with context.database.read() as session:
        noted = [session.get(Report, report) for report in (before, after)]
        assert [(report.deck_creator_id, report.former_creator_ids) for report in noted] == [
            (hugo, [str(alice), str(nina)])
        ] * 2
