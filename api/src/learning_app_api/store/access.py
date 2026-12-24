"""Reads every path between a person and the objects. Decides nothing (TAD, section 4)."""

from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import CursorResult, Select, delete, or_, select
from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.store.tables import (
    Card,
    Deck,
    Grant,
    Invitation,
    Label,
    LabelItem,
    Membership,
    ReadingLink,
    User,
)

type Target = Deck | Card | Label


def grants_to(session: Session, person: UUID) -> list[Grant]:
    """Given to the person, and to the groups they accepted to be in (D-116)."""
    groups = select(Membership.group_id).where(Membership.user_id == person)
    return list(
        session.scalars(
            select(Grant).where(or_(Grant.user_id == person, Grant.group_id.in_(groups)))
        )
    )


def members_of(session: Session, group_ids: Iterable[UUID]) -> dict[UUID, list[UUID]]:
    rows = session.execute(
        select(Membership.group_id, Membership.user_id).where(
            Membership.group_id.in_(list(group_ids))
        )
    )
    found: dict[UUID, list[UUID]] = {}
    for group, person in rows:
        found.setdefault(group, []).append(person)
    return found


def grant_group(
    session: Session, target: Target, group_id: UUID, right: Right, *, by: UUID, now: datetime
) -> Grant:
    """A group has one right at most on an object: this one replaces it."""
    found = find_group_grant(session, target, group_id)
    if found is None:
        found = Grant(group_id=group_id, granted_by=by, created_at=now, **_object(target))
        session.add(found)
    found.right = int(right)
    session.flush()
    return found


def find_group_grant(session: Session, target: Target, group_id: UUID) -> Grant | None:
    return session.scalar(
        select(Grant).where(column(Grant, target) == target.id, Grant.group_id == group_id)
    )


def invitations_to(session: Session, person: UUID, now: datetime) -> list[Invitation]:
    """Those sent to the address of this person, if Google gave it: a typed address opens nothing
    (D-163)."""
    return list(
        session.scalars(
            select(Invitation)
            .join(User, User.email == Invitation.email)
            .where(User.id == person, User.google_id.is_not(None), Invitation.expires_at > now)
        )
    )


def _linked(now: datetime) -> Select:
    """The labels that a reading link shows: whoever has it reads them (D-97)."""
    return select(ReadingLink.label_id).where(
        ReadingLink.label_id.is_not(None), ReadingLink.expires_at > now
    )


def shared_labels_of(session: Session, person: UUID, now: datetime) -> set[UUID]:
    """The labels created by this person that give a right to someone, or that a reading link
    shows: folders."""
    own = select(Label.id).where(Label.creator_id == person)
    granted = select(Grant.label_id).distinct().where(Grant.label_id.in_(own))
    invited = (
        select(Invitation.label_id)
        .distinct()
        .where(Invitation.label_id.in_(own), Invitation.expires_at > now)
    )
    linked = select(Label.id).where(Label.id.in_(own), Label.id.in_(_linked(now)))
    return {*session.scalars(granted), *session.scalars(invited), *session.scalars(linked)}


def items_in(session: Session, label_ids: Iterable[UUID]) -> list[LabelItem]:
    return list(session.scalars(select(LabelItem).where(LabelItem.label_id.in_(list(label_ids)))))


def column(table: type[Grant] | type[Invitation], target: Target):
    """Where this kind of object is written."""
    if isinstance(target, Deck):
        return table.deck_id
    return table.card_id if isinstance(target, Card) else table.label_id


def grants_on(session: Session, target: Target) -> list[Grant]:
    return list(
        session.scalars(
            select(Grant).where(column(Grant, target) == target.id).order_by(Grant.created_at)
        )
    )


def invitations_on(session: Session, target: Target, now: datetime) -> list[Invitation]:
    return list(
        session.scalars(
            select(Invitation)
            .where(column(Invitation, target) == target.id, Invitation.expires_at > now)
            .order_by(Invitation.created_at)
        )
    )


def find_grant(session: Session, grant_id: UUID) -> Grant | None:
    return session.get(Grant, grant_id)


def find_invitation(session: Session, invitation_id: UUID) -> Invitation | None:
    return session.get(Invitation, invitation_id)


def grant(
    session: Session,
    target: Target,
    person: UUID,
    right: Right,
    *,
    by: UUID | None,
    now: datetime,
) -> Grant:
    """A person has one right at most on an object: this one replaces it."""
    found = find_grant_of(session, target, person)
    if found is None:
        found = Grant(user_id=person, granted_by=by, created_at=now, **_object(target))
        session.add(found)
    found.right = int(right)
    session.flush()
    return found


def invite(
    session: Session,
    target: Target,
    email: str,
    right: Right,
    *,
    by: UUID,
    now: datetime,
    expires_at: datetime,
) -> None:
    """Again to the same address: the new right and the new date replace the old ones. Only for
    one's own invitations: the others do not know that this address has one already."""
    found = session.scalar(
        select(Invitation).where(
            column(Invitation, target) == target.id,
            Invitation.email == email,
            Invitation.invited_by == by,
        )
    )
    if found is None:
        found = Invitation(email=email, invited_by=by, created_at=now, **_object(target))
        session.add(found)
    found.right, found.expires_at = int(right), expires_at


def delete_row(session: Session, row: Grant | Invitation) -> None:
    session.delete(row)
    session.flush()


def delete_invitations(session: Session, before: datetime) -> int:
    """The address goes with the right (D-64)."""
    found: CursorResult = session.execute(delete(Invitation).where(Invitation.expires_at <= before))
    return found.rowcount


def target_of(session: Session, row: Grant | Invitation) -> Target:
    if row.deck_id:
        return session.get_one(Deck, row.deck_id)
    if row.card_id:
        return session.get_one(Card, row.card_id)
    return session.get_one(Label, row.label_id)


def find_labels(session: Session, label_ids: list[UUID]) -> list[Label]:
    return list(session.scalars(select(Label).where(Label.id.in_(label_ids))))


def is_shared(session: Session, label: Label, now: datetime) -> bool:
    return bool(
        grants_on(session, label)
        or invitations_on(session, label, now)
        or session.scalar(_linked(now).where(ReadingLink.label_id == label.id).limit(1))
    )


def remove_all_rights(session: Session, label: Label) -> None:
    """Reading links included: nobody else reads it any more (#48)."""
    for table in (Grant, Invitation, ReadingLink):
        session.execute(delete(table).where(table.label_id == label.id))


def labels_with_old_invitations(session: Session, before: datetime) -> list[Label]:
    old = select(Invitation.label_id).where(
        Invitation.label_id.is_not(None), Invitation.expires_at <= before
    )
    return list(session.scalars(select(Label).where(Label.id.in_(old))))


def folders_of(session: Session, target: Deck | Card, now: datetime) -> list[Label]:
    """The shared labels that this object carries."""
    carried = LabelItem.deck_id if isinstance(target, Deck) else LabelItem.card_id
    return list(
        session.scalars(
            select(Label)
            .join(LabelItem, LabelItem.label_id == Label.id)
            .where(
                carried == target.id,
                or_(
                    Label.id.in_(select(Grant.label_id).where(Grant.label_id.is_not(None))),
                    Label.id.in_(
                        select(Invitation.label_id).where(
                            Invitation.label_id.is_not(None), Invitation.expires_at > now
                        )
                    ),
                    Label.id.in_(_linked(now)),
                ),
            )
            .order_by(Label.id)
        )
    )


def shared_among(session: Session, deck_ids: list[UUID], now: datetime) -> set[UUID]:
    """The decks on which someone has a right, or will have one, directly or by a folder."""
    valid = Invitation.expires_at > now
    granted = select(Grant.label_id).where(Grant.label_id.is_not(None))
    invited = select(Invitation.label_id).where(Invitation.label_id.is_not(None), valid)
    queries = (
        select(Grant.deck_id).where(Grant.deck_id.in_(deck_ids)),
        select(Invitation.deck_id).where(Invitation.deck_id.in_(deck_ids), valid),
        select(LabelItem.deck_id).where(
            LabelItem.deck_id.in_(deck_ids),
            or_(LabelItem.label_id.in_(granted), LabelItem.label_id.in_(invited)),
        ),
    )
    return {deck for query in queries for deck in session.scalars(query)}


def pseudonyms(session: Session, persons: Iterable[UUID]) -> dict[UUID, str]:
    """What the others see of them (D-60). A guest has none."""
    rows = session.execute(
        select(User.id, User.pseudonym).where(
            User.id.in_(list(persons)), User.pseudonym.is_not(None)
        )
    )
    return {person: name for person, name in rows}


def known_to(session: Session, person: UUID) -> list[str]:
    """The pseudonyms of the persons to whom this one already gave something."""
    return list(
        session.scalars(
            select(User.pseudonym)
            .where(
                User.id.in_(
                    select(Grant.user_id).where(
                        Grant.granted_by == person, Grant.user_id.is_not(None)
                    )
                ),
                User.id != person,
            )
            .order_by(User.pseudonym_key)
        )
    )


def _object(target: Target) -> dict[str, UUID]:
    return {column(Grant, target).key: target.id}


def find_grant_of(session: Session, target: Target, person: UUID) -> Grant | None:
    return session.scalar(
        select(Grant).where(column(Grant, target) == target.id, Grant.user_id == person)
    )


def label_name(session: Session, label_id: UUID) -> str:
    return session.get_one(Label, label_id).name
