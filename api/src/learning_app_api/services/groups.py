"""Groups: labels on people (D-39). Nobody enters without accepting (D-116). Those responsible
are its creator and its moderators; members only receive what the group is given."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.accounts import pseudonym_key
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.domain.groups.invitees import SEPARATORS, Invitee, Line, read_invitees
from learning_app_api.domain.labels.names import key_of
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import require_account
from learning_app_api.services.context import Conflict, Context, Forbidden, NotFound, Refused
from learning_app_api.services.notifications import Opens, notify
from learning_app_api.services.text import accepted
from learning_app_api.store import access as access_store
from learning_app_api.store import accounts as account_store
from learning_app_api.store import class_tracking as tracking_store
from learning_app_api.store import groups as store
from learning_app_api.store.tables import GroupInvitation, Label, User


class Role(StrEnum):
    OWNER = "owner"
    MODERATOR = "moderator"
    MEMBER = "member"
    # Not in it yet: can only answer.
    INVITED = "invited"


RESPONSIBLE = frozenset({Role.OWNER, Role.MODERATOR})


class InvitationState(StrEnum):
    WAITING = "waiting"
    # Declined or expired: those responsible never learn which (D-116).
    NO_FOLLOW_UP = "no_follow_up"


@dataclass(frozen=True)
class GroupSummary:
    id: UUID
    name: str
    role: Role
    member_count: int


@dataclass(frozen=True)
class Member:
    id: UUID
    pseudonym: str
    # Only when they chose to show it to those responsible (D-96).
    name: str | None
    moderator: bool
    is_me: bool


@dataclass(frozen=True)
class SentInvitation:
    id: UUID
    # A pseudonym, or the address that the person who asks typed (D-64). None otherwise.
    to: str | None
    state: InvitationState
    expires_at: datetime


@dataclass(frozen=True)
class GroupContent:
    id: UUID
    name: str
    role: Role
    # The pseudonym of who created it.
    owner: str
    member_count: int
    # For those responsible only.
    members: list[Member]
    invitations: list[SentInvitation]
    # For a member: their own choice.
    show_name: bool | None
    # For an invited person: the invitation to answer.
    invitation_id: UUID | None
    # Who sees the progress of members: told before entering (D-108, CA-77).
    tracked_by: list[str]
    # For a member of a group with a teacher: whether they share it (D-115).
    sharing_progress: bool | None


@dataclass(frozen=True)
class ReceivedInvitation:
    id: UUID
    group_id: UUID
    group_name: str
    invited_by: str | None
    expires_at: datetime
    tracked_by: list[str]


@dataclass(frozen=True)
class InviteesPreview:
    lines: list[Invitee]
    to_invite: int


def create_group(
    context: Context, person: UUID | None, name: str, invitees: str, *, now: datetime
) -> UUID:
    """With the list of people to invite. No link is made (D-114, CA-82)."""
    with context.database.write() as session:
        me = require_account(session, person)
        name = accepted(clean_line, "name", name, context.settings.label_name_max_chars)
        if key_of(name) in {key_of(other) for other in store.names_of_groups(session, me.id)}:
            raise Conflict("group_name_taken")
        group = store.add_group(session, me.id, name, now=now)
        _invite(context, session, me, group, invitees, now=now)
        return group.id


def preview_invitees(context: Context, person: UUID | None, invitees: str) -> InviteesPreview:
    """What each line will become, before anything is sent (CA-43)."""
    with context.database.read() as session:
        require_account(session, person)
        read = _read(context, session, invitees)
        return InviteesPreview(read.found, len(read.valid))


def invite(
    context: Context, person: UUID | None, group_id: UUID, invitees: str, *, now: datetime
) -> int:
    """How many invitations were sent. Those responsible only (CA-46, CA-47)."""
    with context.database.write() as session:
        me = require_account(session, person)
        group, _ = responsible(session, me.id, group_id)
        return _invite(context, session, me, group, invitees, now=now)


def list_groups(context: Context, person: UUID | None) -> list[GroupSummary]:
    if person is None:
        return []
    with context.database.read() as session:
        groups = store.groups_of(session, person)
        counts = store.member_counts(session, [group.id for group in groups])
        found = [
            GroupSummary(
                group.id, group.name, role_of(session, person, group), counts.get(group.id, 0)
            )
            for group in groups
        ]
        return sorted(found, key=lambda group: (key_of(group.name), group.id))


def read_group(
    context: Context, person: UUID | None, group_id: UUID, *, now: datetime
) -> GroupContent:
    with context.database.read() as session:
        group, role, invitation = _seen_by(session, person, group_id, now)
        members = store.members_of(session, group.id)
        owner = account_store.find_person(session, group.creator_id)
        responsible = role in RESPONSIBLE
        mine = next((m for m, user in members if user.id == person), None)
        return GroupContent(
            group.id,
            group.name,
            role,
            owner.pseudonym or "" if owner else "",
            len(members),
            [_member(membership, user, person) for membership, user in members]
            if responsible
            else [],
            _sent(session, person, group, now) if responsible else [],
            mine.show_name if mine else None,
            invitation.id if invitation else None,
            tracked_by(session, group.id),
            person not in tracking_store.stopped_in(session, group.id) if mine else None,
        )


def my_invitations(context: Context, person: UUID | None, *, now: datetime):
    """Shown in "Me > Groups" even when the notification is turned off (CA-83)."""
    if person is None:
        return []
    with context.database.read() as session:
        me = require_account(session, person)
        waiting = [
            invitation
            for invitation in store.waiting_for(
                session, me.id, account_store.verified_email(me), now
            )
            if store.find_membership(session, invitation.group_id, me.id) is None
        ]
        groups = {
            invitation.group_id: store.find_group(session, invitation.group_id)
            for invitation in waiting
        }
        names = access_store.pseudonyms(session, {i.invited_by for i in waiting if i.invited_by})
        return [
            ReceivedInvitation(
                invitation.id,
                invitation.group_id,
                groups[invitation.group_id].name,
                names.get(invitation.invited_by),
                invitation.expires_at,
                tracked_by(session, invitation.group_id),
            )
            for invitation in waiting
            if groups[invitation.group_id]
        ]


def answer_invitation(
    context: Context,
    person: UUID | None,
    invitation_id: UUID,
    *,
    accept: bool,
    show_name: bool | None,
    share_progress: bool = True,
    now: datetime,
) -> None:
    """Showing one's name is asked, never answered in advance (D-96)."""
    with context.database.write() as session:
        me = require_account(session, person)
        invitation = _invitation_to(session, me, invitation_id, now)
        if not accept:
            invitation.declined_at = now
            return
        if show_name is None:
            raise Refused("show_name_missing")
        if store.find_membership(session, invitation.group_id, me.id) is None:
            store.add_member(session, invitation.group_id, me.id, show_name=show_name, now=now)
            tracking_store.set_sharing(session, invitation.group_id, me.id, share_progress, now)
        email = account_store.verified_email(me)
        store.delete_answered(session, invitation.group_id, me.id, email)


def cancel_invitation(context: Context, person: UUID | None, invitation_id: UUID) -> None:
    with context.database.write() as session:
        invitation = store.find_invitation(session, invitation_id)
        if invitation is None or person is None:
            raise NotFound("invitation_not_found")
        responsible(session, person, invitation.group_id)
        session.delete(invitation)


def set_moderator(
    context: Context, person: UUID | None, membership_id: UUID, moderator: bool
) -> None:
    """By the owner only."""
    with context.database.write() as session:
        membership = _membership(session, person, membership_id)
        if role_of(session, person, store.find_group(session, membership.group_id)) != Role.OWNER:
            raise Forbidden
        membership.moderator = moderator


def remove_member(context: Context, person: UUID | None, membership_id: UUID) -> None:
    """A moderator removes members, not other moderators."""
    with context.database.write() as session:
        membership = _membership(session, person, membership_id)
        role = role_of(session, person, store.find_group(session, membership.group_id))
        if role not in RESPONSIBLE or (membership.moderator and role != Role.OWNER):
            raise Forbidden
        session.delete(membership)


def leave_group(context: Context, person: UUID | None, group_id: UUID) -> None:
    with context.database.write() as session:
        membership = store.find_membership(session, group_id, person) if person else None
        if membership is None:
            raise NotFound("group_not_found")
        session.delete(membership)


def show_my_name(context: Context, person: UUID | None, group_id: UUID, show: bool) -> None:
    """Group by group, at any time (D-96)."""
    with context.database.write() as session:
        membership = store.find_membership(session, group_id, person) if person else None
        if membership is None:
            raise NotFound("group_not_found")
        membership.show_name = show


def rename_group(context: Context, person: UUID | None, group_id: UUID, name: str) -> None:
    with context.database.write() as session:
        group = _owned(session, person, group_id)
        name = accepted(clean_line, "name", name, context.settings.label_name_max_chars)
        others = [n for n in store.names_of_groups(session, group.creator_id) if n != group.name]
        if key_of(name) in {key_of(other) for other in others}:
            raise Conflict("group_name_taken")
        group.name = name


def delete_group(context: Context, person: UUID | None, group_id: UUID) -> None:
    """Its members lose what it gave them."""
    with context.database.write() as session:
        session.delete(_owned(session, person, group_id))


def delete_old_group_invitations(context: Context, now: datetime) -> int:
    """Once expired for as long again: "without follow-up" has been seen."""
    with context.database.write() as session:
        before = now - timedelta(days=context.settings.invitation_days)
        return store.delete_invitations_before(session, before)


def _invite(
    context: Context, session: Session, me: User, group: Label, invitees: str, *, now: datetime
) -> int:
    read = _read(context, session, invitees)
    expires_at = now + timedelta(days=context.settings.invitation_days)
    members = {user.id for _, user in store.members_of(session, group.id)} | {group.creator_id}
    sent = 0
    for invitee in read.valid:
        if invitee.line is Line.ADDRESS:
            if invitee.value == me.email:
                continue
            store.invite(
                session, group.id, email=invitee.value, by=me.id, now=now, expires_at=expires_at
            )
            # Told in the app if the address has an account; the inviter never learns it (D-62).
            told = set(account_store.find_by_email(session, invitee.value)) - members
        else:
            found = account_store.find_by_pseudonym(session, invitee.value)
            if found is None or found.id in members:
                continue
            store.invite(
                session, group.id, person=found.id, by=me.id, now=now, expires_at=expires_at
            )
            told = {found.id}
        sent += 1
        notify(
            session,
            told,
            NotificationKind.GROUP_INVITED,
            actor=me.id,
            target=(Opens.GROUP, group.id),
            now=now,
            name=group.name,
        )
    return sent


def _read(context: Context, session: Session, text: str):
    max_lines = context.settings.member_list_max
    candidates = [part.strip().removeprefix("@") for part in SEPARATORS.split(text)]
    known = {
        pseudonym_key(candidate)
        for candidate in candidates
        if account_store.find_by_pseudonym(session, candidate)
    }
    addresses = context.settings.share_by_address
    return read_invitees(text, known, max_lines=max_lines, addresses=addresses)


def role_of(session: Session, person: UUID | None, group: Label | None) -> Role | None:
    if person is None or group is None:
        return None
    if group.creator_id == person:
        return Role.OWNER
    membership = store.find_membership(session, group.id, person)
    if membership is None:
        return None
    return Role.MODERATOR if membership.moderator else Role.MEMBER


def _seen_by(
    session: Session, person: UUID | None, group_id: UUID, now: datetime
) -> tuple[Label, Role, GroupInvitation | None]:
    group = store.find_group(session, group_id)
    role = role_of(session, person, group)
    if group and role:
        return group, role, None
    if group and person:
        email = account_store.verified_email(account_store.find_person(session, person))
        for invitation in store.waiting_for(session, person, email, now):
            if invitation.group_id == group.id:
                return group, Role.INVITED, invitation
    raise NotFound("group_not_found")


def responsible(session: Session, person: UUID, group_id: UUID) -> tuple[Label, Role]:
    group = store.find_group(session, group_id)
    role = role_of(session, person, group)
    if group is None or role is None:
        raise NotFound("group_not_found")
    if role not in RESPONSIBLE:
        raise Forbidden
    return group, role


def _owned(session: Session, person: UUID | None, group_id: UUID) -> Label:
    group = store.find_group(session, group_id)
    role = role_of(session, person, group)
    if group is None or role is None:
        raise NotFound("group_not_found")
    if role != Role.OWNER:
        raise Forbidden
    return group


def _membership(session: Session, person: UUID | None, membership_id: UUID):
    membership = store.find_membership_by_id(session, membership_id)
    group = membership and store.find_group(session, membership.group_id)
    if membership is None or role_of(session, person, group) is None:
        raise NotFound("member_not_found")
    return membership


def _invitation_to(
    session: Session, me: User, invitation_id: UUID, now: datetime
) -> GroupInvitation:
    email = account_store.verified_email(me)
    for invitation in store.waiting_for(session, me.id, email, now):
        if invitation.id == invitation_id:
            return invitation
    raise NotFound("invitation_not_found")


def tracked_by(session: Session, group_id: UUID) -> list[str]:
    """The pseudonyms of those who declared teaching the group."""
    names = access_store.pseudonyms(session, tracking_store.teachers_of(session, group_id))
    return sorted(names.values(), key=str.casefold)


def full_name(user: User) -> str | None:
    return " ".join(filter(None, [user.first_name, user.last_name])) or None


def _member(membership, user: User, person: UUID | None) -> Member:
    return Member(
        membership.id,
        user.pseudonym or "",
        full_name(user) if membership.show_name else None,
        membership.moderator,
        user.id == person,
    )


def _sent(
    session: Session, person: UUID | None, group: Label, now: datetime
) -> list[SentInvitation]:
    invitations = store.invitations_on(session, group.id)
    names = access_store.pseudonyms(session, {i.user_id for i in invitations if i.user_id})
    return [
        SentInvitation(
            invitation.id,
            names.get(invitation.user_id)
            if invitation.user_id
            else invitation.email
            if invitation.invited_by == person
            else None,
            InvitationState.NO_FOLLOW_UP
            if invitation.declined_at or invitation.expires_at <= now
            else InvitationState.WAITING,
            invitation.expires_at,
        )
        for invitation in invitations
    ]
