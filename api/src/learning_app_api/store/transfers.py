"""Transfers of the role of creator. Decides nothing."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, delete, or_, select, update
from sqlalchemy.orm import Session

from learning_app_api.store.tables import Card, Deck, Label, Membership, Transfer


def find(session: Session, kind: str, target_id: UUID) -> Transfer | None:
    return session.scalar(
        select(Transfer).where(Transfer.target_kind == kind, Transfer.target_id == target_id)
    )


def find_by_id(session: Session, transfer_id: UUID) -> Transfer | None:
    return session.get(Transfer, transfer_id)


def start(session: Session, kind: str, target_id: UUID, *, now: datetime) -> Transfer:
    transfer = Transfer(target_kind=kind, target_id=target_id, tried=[], started_at=now)
    session.add(transfer)
    return transfer


def offered_to(session: Session, person: UUID, now: datetime) -> list[Transfer]:
    return list(
        session.scalars(
            select(Transfer)
            .where(Transfer.candidate_id == person, Transfer.answer_by > now)
            .order_by(Transfer.answer_by)
        )
    )


def overdue(session: Session, now: datetime, suggested_before: datetime) -> list[Transfer]:
    """A deadline missed, or a suggestion the creator did not answer in time."""
    return list(
        session.scalars(
            select(Transfer).where(
                or_(
                    and_(Transfer.candidate_id.is_not(None), Transfer.answer_by <= now),
                    and_(
                        Transfer.suggested_id.is_not(None),
                        Transfer.suggested_at <= suggested_before,
                    ),
                )
            )
        )
    )


def moderators_of(session: Session, label: Label) -> dict[UUID, datetime]:
    rows = session.execute(
        select(Membership.user_id, Membership.joined_at).where(
            Membership.group_id == label.id, Membership.moderator.is_(True)
        )
    )
    return {person: joined for person, joined in rows}


def erase_object(session: Session, target: Deck | Card | Label) -> None:
    """For good: its cards, labels and rights go with it."""
    table = type(target)
    session.execute(delete(table).where(table.id == target.id))


def hand_cards(session: Session, deck_id: UUID, before: UUID, after: UUID) -> None:
    session.execute(
        update(Card)
        .where(Card.deck_id == deck_id, Card.creator_id == before)
        .values(creator_id=after)
        .execution_options(synchronize_session=False)
    )
