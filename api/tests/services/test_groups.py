"""CA-43, CA-46, CA-47, CA-82 and CA-83, with the database."""

from datetime import timedelta
from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_notifications import kinds

from learning_app_api.domain.groups.invitees import Line
from learning_app_api.domain.notifications.kinds import NotificationKind, NotificationType
from learning_app_api.services.context import (
    AccountRequired,
    Conflict,
    Context,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.groups import (
    InvitationState,
    Role,
    answer_invitation,
    cancel_invitation,
    create_group,
    delete_group,
    delete_old_group_invitations,
    invite,
    leave_group,
    list_groups,
    my_invitations,
    preview_invitees,
    read_group,
    remove_member,
    set_moderator,
    show_my_name,
)
from learning_app_api.services.notifications import change_setting


def accept(context: Context, person: UUID, show_name: bool = False) -> UUID:
    (invitation,) = my_invitations(context, person, now=NOW)
    answer_invitation(context, person, invitation.id, accept=True, show_name=show_name, now=NOW)
    return invitation.group_id


def members(context: Context, person: UUID, group: UUID) -> list[str]:
    return [member.pseudonym for member in read_group(context, person, group, now=NOW).members]


def test_a_group_with_its_first_invitations(context: Context, alice: UUID, sam: UUID) -> None:
    group = create_group(context, alice, "élève-2nde", "sam_k\nnew@example.com\nsam_k\n?", now=NOW)
    content = read_group(context, alice, group, now=NOW)
    assert (content.name, content.role, content.member_count) == ("élève-2nde", Role.OWNER, 0)
    assert [(i.to, i.state) for i in content.invitations] == [
        ("sam_k", InvitationState.WAITING),
        ("new@example.com", InvitationState.WAITING),
    ]
    assert kinds(context, sam) == [NotificationKind.GROUP_INVITED]
    with pytest.raises(Conflict):
        create_group(context, alice, "ELEVE-2nde", "", now=NOW)
    with pytest.raises(AccountRequired):
        create_group(context, None, "x", "", now=NOW)


def test_the_preview_never_tells_who_has_an_account(context: Context, alice: UUID) -> None:
    account(context, "lea")
    text = "lea\nlea\nlea@example.com\nnobody@example.com\nnot a pseudonym"
    preview = preview_invitees(context, alice, text)
    assert [(one.text, one.line) for one in preview.lines] == [
        ("lea", Line.PSEUDONYM),
        ("lea", Line.DUPLICATE),
        ("lea@example.com", Line.ADDRESS),
        ("nobody@example.com", Line.ADDRESS),
        ("not a pseudonym", Line.UNKNOWN),
    ]
    assert preview.to_invite == 3


def test_until_accepted_one_is_not_a_member(context: Context, alice: UUID, sam: UUID) -> None:
    group = create_group(context, alice, "Classe", "sam_k", now=NOW)
    seen = read_group(context, sam, group, now=NOW)
    assert (seen.role, seen.members, seen.invitations) == (Role.INVITED, [], [])
    assert list_groups(context, sam) == []
    (invitation,) = my_invitations(context, sam, now=NOW)
    with pytest.raises(Refused, match="show_name_missing"):
        answer_invitation(context, sam, invitation.id, accept=True, show_name=None, now=NOW)
    accept(context, sam)
    assert [g.role for g in list_groups(context, sam)] == [Role.MEMBER]
    assert members(context, alice, group) == ["sam_k"]
    assert my_invitations(context, sam, now=NOW) == []
    leave_group(context, sam, group)
    assert members(context, alice, group) == []


def test_found_even_when_the_notification_is_off(context: Context, alice: UUID, sam: UUID) -> None:
    change_setting(context, sam, NotificationType.GROUP_INVITATION, False)
    create_group(context, alice, "Classe", "sam_k", now=NOW)
    assert kinds(context, sam) == []
    assert [i.group_name for i in my_invitations(context, sam, now=NOW)] == ["Classe"]


def test_an_address_invitation_waits_for_the_account(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "nina@example.com", now=NOW)
    nina = account(context, "nina")
    assert accept(context, nina) == group


@pytest.mark.parametrize("declined", [True, False])
def test_declined_or_expired_looks_the_same(
    context: Context, alice: UUID, sam: UUID, declined: bool
) -> None:
    group = create_group(context, alice, "Classe", "sam_k", now=NOW)
    later = NOW + timedelta(days=31)
    if declined:
        (invitation,) = my_invitations(context, sam, now=NOW)
        answer_invitation(context, sam, invitation.id, accept=False, show_name=None, now=NOW)
    (sent,) = read_group(context, alice, group, now=later).invitations
    assert sent.state is InvitationState.NO_FOLLOW_UP
    assert my_invitations(context, sam, now=later) == []
    with pytest.raises(NotFound):
        read_group(context, sam, group, now=later)
    assert delete_old_group_invitations(context, later + timedelta(days=30)) == 1


def test_a_moderator_invites_and_removes_members(context: Context, alice: UUID, sam: UUID) -> None:
    group = create_group(context, alice, "Classe", "sam_k\nlea", now=NOW)
    lea = account(context, "lea")
    invite(context, alice, group, "lea", now=NOW)
    accept(context, sam)
    accept(context, lea, show_name=True)
    by_name = {m.pseudonym: m.id for m in read_group(context, alice, group, now=NOW).members}

    with pytest.raises(Forbidden):
        invite(context, sam, group, "nina@example.com", now=NOW)
    with pytest.raises(Forbidden):
        set_moderator(context, sam, by_name["sam_k"], True)
    set_moderator(context, alice, by_name["sam_k"], True)
    assert read_group(context, sam, group, now=NOW).role is Role.MODERATOR
    assert invite(context, sam, group, "nina@example.com", now=NOW) == 1
    remove_member(context, sam, by_name["lea"])
    assert members(context, alice, group) == ["sam_k"]
    with pytest.raises(Forbidden):
        delete_group(context, sam, group)


def test_a_member_cannot_invite_nor_see_the_others(
    context: Context, alice: UUID, sam: UUID
) -> None:
    group = create_group(context, alice, "Classe", "sam_k\nlea", now=NOW)
    lea = account(context, "lea")
    invite(context, alice, group, "lea", now=NOW)
    accept(context, sam)
    accept(context, lea)
    seen = read_group(context, sam, group, now=NOW)
    assert (seen.members, seen.invitations, seen.owner) == ([], [], "alice_d")
    lea_id = next(m.id for m in read_group(context, alice, group, now=NOW).members if not m.is_me)
    invite(context, alice, group, "nina@example.com", now=NOW)
    (waiting,) = read_group(context, alice, group, now=NOW).invitations
    for refused in (
        lambda: invite(context, sam, group, "nina@example.com", now=NOW),
        lambda: remove_member(context, sam, lea_id),
        lambda: cancel_invitation(context, sam, waiting.id),
    ):
        with pytest.raises(Forbidden):
            refused()
    with pytest.raises(NotFound):
        invite(context, account(context, "eve"), group, "x@example.com", now=NOW)


def test_names_only_to_those_responsible_and_only_if_chosen(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "lea", now=NOW)
    lea = account(context, "lea")
    invite(context, alice, group, "lea", now=NOW)
    accept(context, lea, show_name=False)
    (member,) = read_group(context, alice, group, now=NOW).members
    assert member.name is None
    show_my_name(context, lea, group, True)
    with context.database.write() as session:
        from sqlalchemy import text

        session.execute(text("UPDATE users SET first_name = 'Léa' WHERE pseudonym = 'lea'"))
    (member,) = read_group(context, alice, group, now=NOW).members
    assert member.name == "Léa"
    assert "example.com" not in repr(read_group(context, alice, group, now=NOW))
