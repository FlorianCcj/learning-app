from datetime import datetime
from uuid import UUID

from sqlalchemy import CursorResult, and_, delete, exists, func, select, update
from sqlalchemy.orm import Session, aliased

from learning_app_api.domain.accounts import Identity, pseudonym_key
from learning_app_api.store.tables import (
    Card,
    CardProgress,
    CardSuspension,
    Deck,
    Exam,
    ImportDraft,
    Label,
    LabelItem,
    LoginSession,
    Rating,
    ReadingLinkUse,
    User,
)

ACCOUNT = "account"
GUEST = "guest"


def find_person(session: Session, person: UUID) -> User | None:
    return session.get(User, person)


def find_by_email(session: Session, email: str) -> list[UUID]:
    """Google verified the address; two accounts can share one over time."""
    return list(session.scalars(select(User.id).where(User.email == email, User.kind == ACCOUNT)))


def find_by_google_id(session: Session, google_id: str) -> User | None:
    return session.scalar(select(User).where(User.google_id == google_id))


def find_by_pseudonym(session: Session, pseudonym: str) -> User | None:
    return session.scalar(select(User).where(User.pseudonym_key == pseudonym_key(pseudonym)))


def add_account(
    session: Session,
    identity: Identity,
    pseudonym: str,
    *,
    first_name: str | None,
    last_name: str | None,
    now: datetime,
) -> User:
    account = User(
        kind=ACCOUNT,
        created_at=now,
        google_id=identity.google_id,
        email=identity.email,
        pseudonym=pseudonym,
        pseudonym_key=pseudonym_key(pseudonym),
        first_name=first_name,
        last_name=last_name,
        age_declared_at=now,
    )
    session.add(account)
    session.flush()
    return account


def count_cards_created(session: Session, person: UUID) -> int:
    return session.scalar(select(func.count()).select_from(Card).where(Card.creator_id == person))


def give_everything(session: Session, guest: UUID, account: UUID) -> int:
    """What a session without an account made goes to the account, and the session's person
    disappears (D-45). How many decks moved."""
    # The same card reviewed on both sides: the account keeps its own progress (D-137).
    _drop_known(session, CardProgress, ("card_id", "part"), guest, account)
    _drop_known(session, CardSuspension, ("card_id",), guest, account)
    _drop_known(session, Rating, ("id",), guest, account)
    _drop_known(session, ReadingLinkUse, ("link_id",), guest, account)
    for table in (CardProgress, CardSuspension, Rating, Exam, ImportDraft, ReadingLinkUse):
        session.execute(update(table).where(table.user_id == guest).values(user_id=account))
    session.execute(update(LabelItem).where(LabelItem.added_by == guest).values(added_by=account))
    for table in (Label, Card):
        session.execute(update(table).where(table.creator_id == guest).values(creator_id=account))
    moved: CursorResult = session.execute(
        update(Deck).where(Deck.creator_id == guest).values(creator_id=account)
    )
    old, new = session.get_one(User, guest), session.get_one(User, account)
    new.new_cards_per_session = new.new_cards_per_session or old.new_cards_per_session
    session.delete(old)
    session.flush()
    return moved.rowcount


def delete_guests(session: Session, before: datetime) -> int:
    """Those whose last visit was before this time, with everything they made."""
    visited = exists().where(LoginSession.user_id == User.id, LoginSession.last_seen_at >= before)
    gone = list(
        session.scalars(
            select(User.id).where(User.kind == GUEST, User.created_at < before, ~visited)
        )
    )
    for person in gone:
        session.execute(delete(Label).where(Label.creator_id == person))
        session.execute(delete(Deck).where(Deck.creator_id == person))
        session.execute(delete(User).where(User.id == person))
    return len(gone)


def _drop_known(session: Session, table, columns: tuple[str, ...], guest: UUID, account: UUID):
    other = aliased(table)
    same = and_(*(getattr(other, name) == getattr(table, name) for name in columns))
    session.execute(
        delete(table)
        .where(table.user_id == guest, exists().where(other.user_id == account, same))
        .execution_options(synchronize_session=False)
    )


def is_account(session: Session, person: UUID) -> bool:
    found = find_person(session, person)
    return found is not None and found.kind == ACCOUNT
