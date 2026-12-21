"""CA-23, CA-76, CA-77, CA-78, CA-79, CA-83 and CA-103, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_group_sharing import classroom
from tests.services.test_groups import accept
from tests.services.test_notifications import kinds
from tests.services.test_selection import cards_in

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.class_tracking import (
    Filters,
    declare_teaching,
    my_line,
    read_tracking,
    share_progress,
    student_weeks,
)
from learning_app_api.services.context import Context, Forbidden, NotFound
from learning_app_api.services.decks import choose_for_review
from learning_app_api.services.groups import invite, my_invitations, read_group, set_moderator
from learning_app_api.services.review import rate_card
from learning_app_api.services.sharing import TargetKind, share_with_group

NONE = Filters()


def rate(context: Context, person: UUID, card: UUID, grade: Grade = Grade.GOOD, days: int = 0):
    rate_card(context, person, uuid7(), card_id=card, grade=grade, now=NOW + timedelta(days=days))


def taught(context: Context, teacher: UUID, *names: str):
    """A group that `teacher` teaches, with a deck of four cards given to it."""
    group, people = classroom(context, teacher, *names)
    deck = new_deck(context, teacher, "Analyse")
    cards = cards_in(context, teacher, deck, 4)
    share_with_group(context, teacher, TargetKind.DECK, deck, group, Right.READ, now=NOW)
    declare_teaching(context, teacher, group, True, now=NOW)
    return group, people, deck, cards


def by_name(tracking) -> dict[str, object]:
    return {line.pseudonym: line for line in tracking.students}


def test_only_an_owner_who_declared_teaching_sees_the_tracking(
    context: Context, alice: UUID, sam: UUID
) -> None:
    """CA-76."""
    group, people = classroom(context, alice, "lea")
    with pytest.raises(Forbidden):
        read_tracking(context, alice, group, NONE, now=NOW)
    invite(context, alice, group, "sam_k", now=NOW)
    accept(context, sam)
    members = {m.pseudonym: m.id for m in read_group(context, alice, group, now=NOW).members}
    set_moderator(context, alice, members["sam_k"], True)
    with pytest.raises(Forbidden):
        declare_teaching(context, sam, group, True, now=NOW)
    declare_teaching(context, alice, group, True, now=NOW)
    assert NotificationKind.CLASS_TRACKING_STARTED in kinds(context, people["lea"])
    assert read_group(context, people["lea"], group, now=NOW).tracked_by == ["alice_d"]
    assert [
        line.pseudonym for line in read_tracking(context, alice, group, NONE, now=NOW).students
    ] == [
        "lea",
        "sam_k",
    ]
    for refused in (
        lambda: read_tracking(context, sam, group, NONE, now=NOW),
        lambda: read_tracking(context, people["lea"], group, NONE, now=NOW),
        lambda: student_weeks(context, sam, group, members["sam_k"], now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()
    with pytest.raises(NotFound):
        read_tracking(context, account(context, "eve"), group, NONE, now=NOW)


def test_the_tracking_shows_states_of_the_group_decks_never_grades_nor_other_decks(
    context: Context, alice: UUID
) -> None:
    """CA-79."""
    group, people, deck, cards = taught(context, alice, "lea")
    lea = people["lea"]
    choose_for_review(context, lea, deck, True, now=NOW)
    rate(context, lea, cards[0], Grade.EASY)
    rate(context, lea, cards[1], Grade.AGAIN)
    secret = new_deck(context, lea, "Journal intime")
    (other,) = cards_in(context, lea, secret, 1)
    rate(context, lea, other)
    tracking = read_tracking(context, alice, group, NONE, now=NOW)
    (line,) = tracking.students
    (seen,) = line.decks
    assert (seen.name, seen.added) == ("Analyse", True)
    assert (seen.progress.cards, seen.progress.new, seen.progress.fragile) == (4, 2, 1)
    assert seen.progress.known == 1
    shown = repr(tracking)
    for hidden in ("Journal intime", "grade", "EASY", "AGAIN", "example.com"):
        assert hidden not in shown


def test_a_member_stops_sharing_and_resumes(context: Context, alice: UUID) -> None:
    """CA-77."""
    group, people, _, cards = taught(context, alice, "lea", "hugo")
    lea = people["lea"]
    rate(context, lea, cards[0])
    assert my_line(context, lea, group, now=NOW).progress.cards == 4
    share_progress(context, lea, group, False, now=NOW)
    tracking = read_tracking(context, alice, group, NONE, now=NOW)
    line = by_name(tracking)["lea"]
    assert (line.sharing, line.decks, line.progress, line.last_review) == (False, [], None, None)
    assert tracking.not_sharing == 1
    assert tracking.progress.cards == 4
    with pytest.raises(NotFound):
        student_weeks(context, alice, group, line.membership_id, now=NOW)
    assert read_group(context, lea, group, now=NOW).sharing_progress is False
    share_progress(context, lea, group, True, now=NOW)
    assert by_name(read_tracking(context, alice, group, NONE, now=NOW))["lea"].sharing


def test_an_invitation_not_accepted_shows_nothing(context: Context, alice: UUID) -> None:
    """CA-83, and CA-77: the person is told before entering."""
    group, _, _, _ = taught(context, alice, "lea")
    nina = account(context, "nina")
    invite(context, alice, group, "nina", now=NOW)
    (invitation,) = my_invitations(context, nina, now=NOW)
    assert invitation.tracked_by == ["alice_d"]
    assert "nina" not in by_name(read_tracking(context, alice, group, NONE, now=NOW))


def test_the_filters_add_up_and_the_totals_follow(context: Context, alice: UUID) -> None:
    """CA-78."""
    group, people, _, cards = taught(context, alice, "lea", "hugo", "nina")
    with context.database.write() as session:
        session.execute(text("UPDATE users SET first_name = 'Ursule' WHERE pseudonym = 'nina'"))
    for card in cards[:3]:
        rate(context, people["lea"], card, Grade.EASY)
    rate(context, people["hugo"], cards[0], Grade.EASY)
    with_u = read_tracking(context, alice, group, Filters(text="U"), now=NOW)
    # Nina does not show her name to those responsible: it is not searched.
    assert sorted(by_name(with_u)) == ["hugo"]
    assert with_u.progress.cards == 4
    below = read_tracking(context, alice, group, Filters(known_below=50), now=NOW)
    assert sorted(by_name(below)) == ["hugo", "nina"]
    assert below.progress.cards == 8
    both = read_tracking(context, alice, group, Filters(text="o", known_below=50), now=NOW)
    assert sorted(by_name(both)) == ["hugo"]
    assert (both.progress.cards, both.progress.known) == (4, 1)


def test_week_by_week_since_entering_the_group(context: Context, alice: UUID) -> None:
    """CA-103."""
    group, people, _, cards = taught(context, alice, "lea")
    lea = people["lea"]
    rate(context, lea, cards[0], Grade.EASY, days=8)
    line = by_name(read_tracking(context, alice, group, NONE, now=NOW))["lea"]
    found = student_weeks(context, alice, group, line.membership_id, now=NOW + timedelta(days=20))
    assert [week.at for week in found] == [
        NOW + timedelta(days=7),
        NOW + timedelta(days=14),
        NOW + timedelta(days=20),
    ]
    assert [week.progress.new for week in found] == [4, 3, 3]
    assert all(week.at > NOW for week in found)
    assert "grade" not in repr(found)
