from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import GroupInvitation, Label, Membership, User

PEOPLE = "people"


def add_group(session: Session, person: UUID, name: str, *, now: datetime) -> Label:
    group = Label(kind=PEOPLE, creator_id=person, name=name, created_at=now)
    session.add(group)
    session.flush()
    return group


def find_group(session: Session, group_id: UUID) -> Label | None:
    found = session.get(Label, group_id)
    return found if found and found.kind == PEOPLE else None


def groups_of(session: Session, person: UUID) -> list[Label]:
    """Those I created, and those I am a member of."""
    member = select(Membership.group_id).where(Membership.user_id == person)
    return list(
        session.scalars(
            select(Label).where(
                Label.kind == PEOPLE, or_(Label.creator_id == person, Label.id.in_(member))
            )
        )
    )


def names_of_groups(session: Session, person: UUID) -> list[str]:
    return list(
        session.scalars(select(Label.name).where(Label.kind == PEOPLE, Label.creator_id == person))
    )


def find_membership(session: Session, group_id: UUID, person: UUID) -> Membership | None:
    return session.scalar(
        select(Membership).where(Membership.group_id == group_id, Membership.user_id == person)
    )


def find_membership_by_id(session: Session, membership_id: UUID) -> Membership | None:
    return session.get(Membership, membership_id)


def members_of(session: Session, group_id: UUID) -> list[tuple[Membership, User]]:
    rows = session.execute(
        select(Membership, User)
        .join(User, User.id == Membership.user_id)
        .where(Membership.group_id == group_id)
        .order_by(User.pseudonym_key)
    )
    return [(membership, user) for membership, user in rows]


def member_counts(session: Session, group_ids: Iterable[UUID]) -> dict[UUID, int]:
    rows = session.execute(
        select(Membership.group_id, func.count())
        .where(Membership.group_id.in_(list(group_ids)))
        .group_by(Membership.group_id)
    )
    return {group: count for group, count in rows}


def groups_with_member(session: Session, person: UUID) -> list[UUID]:
    return list(session.scalars(select(Membership.group_id).where(Membership.user_id == person)))


def add_member(session: Session, group_id: UUID, person: UUID, *, show_name: bool, now: datetime):
    session.add(Membership(group_id=group_id, user_id=person, show_name=show_name, joined_at=now))


def invite(
    session: Session,
    group_id: UUID,
    *,
    person: UUID | None = None,
    email: str | None = None,
    by: UUID,
    now: datetime,
    expires_at: datetime,
) -> GroupInvitation:
    invitation = GroupInvitation(
        group_id=group_id,
        user_id=person,
        email=email,
        invited_by=by,
        created_at=now,
        expires_at=expires_at,
    )
    session.add(invitation)
    session.flush()
    return invitation


def invitations_on(session: Session, group_id: UUID) -> list[GroupInvitation]:
    return list(
        session.scalars(
            select(GroupInvitation)
            .where(GroupInvitation.group_id == group_id)
            .order_by(GroupInvitation.created_at)
        )
    )


def waiting_for(session: Session, person: UUID, email: str | None, now: datetime):
    """The invitations this person can still answer."""
    to_me = GroupInvitation.user_id == person
    if email:
        to_me = or_(to_me, GroupInvitation.email == email)
    return list(
        session.scalars(
            select(GroupInvitation)
            .where(to_me, GroupInvitation.declined_at.is_(None), GroupInvitation.expires_at > now)
            .order_by(GroupInvitation.created_at)
        )
    )


def find_invitation(session: Session, invitation_id: UUID) -> GroupInvitation | None:
    return session.get(GroupInvitation, invitation_id)


def delete_answered(session: Session, group_id: UUID, person: UUID, email: str | None) -> None:
    """Once in the group, the other invitations to it have no use."""
    to_me = GroupInvitation.user_id == person
    if email:
        to_me = or_(to_me, GroupInvitation.email == email)
    session.execute(delete(GroupInvitation).where(GroupInvitation.group_id == group_id, to_me))


def delete_invitations_before(session: Session, before: datetime) -> int:
    return session.execute(
        delete(GroupInvitation).where(GroupInvitation.expires_at <= before)
    ).rowcount
