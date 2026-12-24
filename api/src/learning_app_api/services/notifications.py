"""What the app tells a person. Nothing leaves the app: no e-mail (D-54)."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind as CardKind
from learning_app_api.domain.cards.content import faces_of, parts_of
from learning_app_api.domain.notifications.kinds import (
    IMPOSED,
    TYPES,
    NotificationKind,
    NotificationType,
)
from learning_app_api.services import clock
from learning_app_api.services.access import (
    readable_cards_among,
    readable_decks_among,
    readable_labels_among,
    require_account,
)
from learning_app_api.services.context import Context, Refused
from learning_app_api.store import access as access_store
from learning_app_api.store import accounts as account_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import groups as group_store
from learning_app_api.store import notifications as store
from learning_app_api.store import transfers as transfer_store
from learning_app_api.store.access import Target
from learning_app_api.store.tables import Card, Deck, Notification

EXCERPT_CHARS = 80


class Opens(StrEnum):
    """Where a notification leads."""

    DECK = "deck"
    CARD = "card"
    LABEL = "label"
    CARD_ERROR = "card_error"
    # A card shared alone is in the virtual deck.
    SHARED_CARDS = "shared_cards"
    # A group, or the invitation to it.
    GROUP = "group"
    # The role of creator offered to me, while I can still answer (D-67).
    TRANSFER = "transfer"


@dataclass(frozen=True)
class Shown:
    id: UUID
    type: NotificationType
    kind: NotificationKind
    # The pseudonym of who did it, as it is today. None: they left.
    actor: str | None
    params: dict[str, str | int]
    # None: what it is about is out of reach. The text stays readable (D-118).
    target: tuple[Opens, UUID] | None
    created_at: datetime
    read: bool


@dataclass(frozen=True)
class Setting:
    type: NotificationType
    enabled: bool
    # Always on (D-117).
    imposed: bool


def notify(
    session: Session,
    persons: Iterable[UUID],
    kind: NotificationKind,
    *,
    actor: UUID | None,
    target: tuple[Opens, UUID] | None = None,
    now: datetime,
    **params: str | int,
) -> None:
    """Not whoever did it, nor those who turned this type off. The names are written as they are
    now: the sentence stays true once the object is gone."""
    type_ = TYPES[kind]
    wanted = store.who_wants(session, {*persons} - {actor}, type_)
    store.add(
        session,
        [
            Notification(
                user_id=person,
                type=type_,
                kind=kind,
                actor_id=actor,
                params=params,
                target_kind=target and target[0],
                target_id=target and target[1],
                created_at=now,
            )
            for person in wanted
        ],
    )


def named(target: Target) -> str:
    """How a sentence calls this object."""
    if not isinstance(target, Card):
        return target.name
    content = deck_store.content_of(target)
    first = parts_of(CardKind(target.kind), target.front)[0]
    text = " ".join(faces_of(content, first).question.split())
    return text if len(text) <= EXCERPT_CHARS else f"{text[: EXCERPT_CHARS - 1]}…"


def opens(target: Target) -> tuple[Opens, UUID]:
    if isinstance(target, Deck):
        return Opens.DECK, target.id
    return (Opens.CARD if isinstance(target, Card) else Opens.LABEL), target.id


def tell_share(
    session: Session, person: UUID, target: Target, right: Right, *, actor: UUID, now: datetime
) -> None:
    notify(
        session,
        [person],
        NotificationKind.SHARE_RECEIVED,
        actor=actor,
        target=opens(target),
        now=now,
        name=named(target),
        right=right.name.lower(),
    )


def tell_waiting_shares(session: Session, person: UUID, *, now: datetime) -> None:
    """What was shared with this address before it had an account (D-64)."""
    for invitation in access_store.invitations_to(session, person, now):
        target = access_store.target_of(session, invitation)
        tell_share(
            session, person, target, Right(invitation.right), actor=invitation.invited_by, now=now
        )


def list_notifications(
    context: Context,
    person: UUID | None,
    *,
    type_: NotificationType | None = None,
    unread: bool = False,
    before: UUID | None = None,
    size: int,
) -> list[Shown]:
    with context.database.read() as session:
        me = require_account(session, person).id
        found = store.list_for(session, me, type_=type_, unread=unread, before=before, size=size)
        actors = access_store.pseudonyms(session, {n.actor_id for n in found if n.actor_id})
        targets = _reachable(session, me, found)
        return [
            Shown(
                n.id,
                NotificationType(n.type),
                NotificationKind(n.kind),
                actors.get(n.actor_id),
                n.params,
                targets.get((n.target_kind, n.target_id)),
                n.created_at,
                n.read_at is not None,
            )
            for n in found
        ]


def count_unread(session: Session, person: UUID) -> int:
    return store.count_unread(session, person)


def mark_read(
    context: Context, person: UUID | None, notification_id: UUID | None = None, *, now: datetime
) -> None:
    """They leave the bell and stay in the history."""
    with context.database.write() as session:
        store.mark_read(session, require_account(session, person).id, notification_id, now=now)


def list_settings(context: Context, person: UUID | None) -> list[Setting]:
    with context.database.read() as session:
        off = store.turned_off(session, require_account(session, person).id)
        return [Setting(type_, type_ not in off, type_ in IMPOSED) for type_ in NotificationType]


def change_setting(
    context: Context, person: UUID | None, type_: NotificationType, enabled: bool
) -> None:
    if type_ in IMPOSED:
        raise Refused("notification_imposed")
    with context.database.write() as session:
        store.turn(session, require_account(session, person).id, type_, on=enabled)


def forget_old_notifications(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.forget(session, now - timedelta(days=context.settings.notification_days))


def _in_or_invited(session: Session, person: UUID, group_id: UUID) -> bool:
    group = group_store.find_group(session, group_id)
    if group is None:
        return False
    if group.creator_id == person or group_store.find_membership(session, group_id, person):
        return True
    email = account_store.verified_email(account_store.find_person(session, person))
    waiting = group_store.waiting_for(session, person, email, clock.now())
    return any(invitation.group_id == group_id for invitation in waiting)


def _reachable(
    session: Session, person: UUID, notifications: list[Notification]
) -> dict[tuple[str, UUID], tuple[Opens, UUID]]:
    """Where each target still leads this person."""
    ids: dict[str, set[UUID]] = {}
    for n in notifications:
        if n.target_id:
            ids.setdefault(n.target_kind, set()).add(n.target_id)
    found = {
        (Opens.DECK, deck): (Opens.DECK, deck)
        for deck in readable_decks_among(session, person, ids.get(Opens.DECK, ()))
    }
    found |= {
        (Opens.LABEL, label): (Opens.LABEL, label)
        for label in readable_labels_among(session, person, ids.get(Opens.LABEL, ()))
    }
    for card, deck in readable_cards_among(session, person, ids.get(Opens.CARD, ())):
        found[Opens.CARD, card.id] = (
            (Opens.DECK, deck.id) if deck else (Opens.SHARED_CARDS, card.id)
        )
    found |= {
        (Opens.GROUP, group): (Opens.GROUP, group)
        for group in ids.get(Opens.GROUP, ())
        if _in_or_invited(session, person, group)
    }
    found |= {
        (Opens.TRANSFER, transfer.id): (Opens.TRANSFER, transfer.id)
        for transfer in transfer_store.offered_to(session, person, clock.now())
        if transfer.id in ids.get(Opens.TRANSFER, ())
    }
    errors = store.find_errors(session, ids.get(Opens.CARD_ERROR, ()))
    cards = readable_cards_among(session, person, {error.card_id for error in errors.values()})
    readable = {card.id for card, _ in cards}
    found |= {
        (Opens.CARD_ERROR, error.id): (Opens.CARD_ERROR, error.id)
        for error in errors.values()
        if error.card_id in readable
    }
    return found
