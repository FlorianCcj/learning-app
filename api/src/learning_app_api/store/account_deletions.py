"""Accounts being deleted, and what erasing one takes. Decides nothing."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from learning_app_api.store.tables import (
    AccountDeletion,
    Card,
    Deck,
    Label,
    LoginSession,
    Table,
    User,
)

DELETED = "deleted"


def find(session: Session, person: UUID) -> AccountDeletion | None:
    return session.get(AccountDeletion, person)


def ask(
    session: Session, person: UUID, designated: dict[str, str], *, now: datetime, erase_at: datetime
) -> None:
    session.merge(
        AccountDeletion(user_id=person, asked_at=now, erase_at=erase_at, designated=designated)
    )


def cancel(session: Session, person: UUID) -> bool:
    return bool(
        session.execute(delete(AccountDeletion).where(AccountDeletion.user_id == person)).rowcount
    )


def due(session: Session, now: datetime) -> list[UUID]:
    return list(
        session.scalars(select(AccountDeletion.user_id).where(AccountDeletion.erase_at <= now))
    )


def sign_out_everywhere(session: Session, person: UUID) -> None:
    session.execute(delete(LoginSession).where(LoginSession.user_id == person))


def decks_created_by(session: Session, person: UUID) -> list[Deck]:
    return list(session.scalars(select(Deck).where(Deck.creator_id == person)))


def labels_created_by(session: Session, person: UUID) -> list[Label]:
    return list(session.scalars(select(Label).where(Label.creator_id == person)))


def erase_personal_rows(session: Session, person: UUID) -> None:
    """Every row that belongs to the person goes, as a deletion of the user would take it: the
    foreign keys say which (CASCADE) and which only forget them (SET NULL). The user stays as a
    tombstone, since decks, cards and labels still name their creator until handed over."""
    for table in Table.metadata.sorted_tables:
        if table.name in {"users", "account_deletions"}:
            continue
        for key in table.foreign_keys:
            if key.column.table.name != "users":
                continue
            column = key.parent
            if key.ondelete == "CASCADE":
                session.execute(delete(table).where(column == person))
            elif key.ondelete == "SET NULL":
                session.execute(update(table).where(column == person).values({column.name: None}))


def hand_cards_to_deck_creators(session: Session, person: UUID) -> None:
    """The cards they wrote in the decks of others go to the creator of each deck (D-38)."""
    owners = select(Deck.creator_id).where(Deck.id == Card.deck_id).scalar_subquery()
    session.execute(
        update(Card)
        .where(Card.creator_id == person, owners != person)
        .values(creator_id=owners)
        .execution_options(synchronize_session=False)
    )


def make_tombstone(session: Session, person: UUID) -> None:
    session.execute(
        update(User)
        .where(User.id == person)
        .values(
            kind=DELETED,
            google_id=None,
            email=None,
            pseudonym=None,
            pseudonym_key=None,
            password_hash=None,
            first_name=None,
            last_name=None,
            age_declared_at=None,
        )
    )
    session.execute(delete(AccountDeletion).where(AccountDeletion.user_id == person))
