"""Handing over the role of creator of a deck, a card or a label (D-21, D-67). The recipient
must accept; the creator keeps the role, and can cancel, until someone has accepted. After a
refusal or a missed deadline, the app suggests the next person in the order of succession
(D-38); without an answer from the creator in time, the role is offered to them."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.access.succession import Heir, order_of_succession
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import persons_on, require_account
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.notifications import Opens, named, notify, opens
from learning_app_api.services.sharing import TargetKind, check_content, reached
from learning_app_api.store import access as access_store
from learning_app_api.store import accounts as account_store
from learning_app_api.store import reports as report_store
from learning_app_api.store import transfers as store
from learning_app_api.store.tables import Card, Deck, Label, Transfer, User

Target = Deck | Card | Label


@dataclass(frozen=True)
class TransferState:
    """To the creator: who is asked, until when, or who the app suggests and when it will
    offer the role to them on its own."""

    candidate: str | None
    answer_by: datetime | None
    suggested: str | None
    offered_at: datetime | None


@dataclass(frozen=True)
class Offer:
    id: UUID
    kind: TargetKind
    target_id: UUID
    name: str
    creator: str | None
    answer_by: datetime


def offer(
    context: Context,
    person: UUID | None,
    kind: TargetKind,
    target_id: UUID,
    to: str,
    *,
    now: datetime,
) -> None:
    """By the creator, to an account other than theirs. Asking someone else replaces the
    person asked before."""
    with context.database.write() as session:
        me = require_account(session, person)
        target = _mine(session, me, kind, target_id)
        heir = account_store.find_by_pseudonym(session, to.strip().removeprefix("@"))
        if heir is None or heir.kind != account_store.ACCOUNT:
            raise NotFound("person_not_found")
        if heir.id == me.id:
            raise Refused("transfer_to_self")
        if _is_tag(session, target, now):
            check_content(session, me.id, target)
        transfer = store.find(session, kind, target.id) or store.start(
            session, kind, target.id, now=now
        )
        _ask(context, session, transfer, target, heir.id, actor=me.id, now=now)


def read_transfer(
    context: Context, person: UUID | None, kind: TargetKind, target_id: UUID
) -> TransferState | None:
    with context.database.read() as session:
        me = require_account(session, person)
        target = _mine(session, me, kind, target_id)
        transfer = store.find(session, kind, target.id)
        if transfer is None:
            return None
        names = {
            id_: account_store.find_person(session, id_).pseudonym  # type: ignore[union-attr]
            for id_ in (transfer.candidate_id, transfer.suggested_id)
            if id_
        }
        reply = timedelta(days=context.settings.transfer_creator_reply_days)
        return TransferState(
            names.get(transfer.candidate_id) if transfer.candidate_id else None,
            transfer.answer_by if transfer.candidate_id else None,
            names.get(transfer.suggested_id) if transfer.suggested_id else None,
            transfer.suggested_at + reply if transfer.suggested_at else None,
        )


def cancel(
    context: Context, person: UUID | None, kind: TargetKind, target_id: UUID, *, now: datetime
) -> None:
    with context.database.write() as session:
        me = require_account(session, person)
        target = _mine(session, me, kind, target_id)
        transfer = store.find(session, kind, target.id)
        if transfer is None:
            return
        if transfer.candidate_id:
            _tell(
                session,
                [transfer.candidate_id],
                NotificationKind.TRANSFER_CANCELLED,
                target,
                me.id,
                now,
            )
        session.delete(transfer)


def my_offers(context: Context, person: UUID | None, *, now: datetime) -> list[Offer]:
    with context.database.read() as session:
        me = require_account(session, person)
        found = []
        for transfer in store.offered_to(session, me.id, now):
            target = _target(session, transfer)
            if target is None:
                continue
            creator = account_store.find_person(session, target.creator_id)
            found.append(
                Offer(
                    transfer.id,
                    TargetKind(transfer.target_kind),
                    target.id,
                    named(target),
                    creator.pseudonym if creator else None,
                    transfer.answer_by,
                )
            )
        return found


def answer(
    context: Context, person: UUID | None, transfer_id: UUID, *, accept: bool, now: datetime
) -> None:
    """Accepting makes them the creator; the one before stays an owner (D-21)."""
    with context.database.write() as session:
        me = require_account(session, person)
        transfer = store.find_by_id(session, transfer_id)
        if (
            transfer is None
            or transfer.candidate_id != me.id
            or transfer.answer_by is None
            or transfer.answer_by <= now
        ):
            raise NotFound("transfer_not_found")
        target = _target(session, transfer)
        if target is None:
            session.delete(transfer)
            raise NotFound("transfer_not_found")
        before = target.creator_id
        if not accept:
            if not transfer.succession:
                _tell(session, [before], NotificationKind.TRANSFER_DECLINED, target, me.id, now)
            _next(context, session, transfer, target, now)
            return
        if not transfer.succession and _is_tag(session, target, now):
            _check_tag(session, before, target)
        target.creator_id = me.id
        if isinstance(target, Deck):
            report_store.follow_creator(session, target.id, me.id)
        mine = access_store.find_grant_of(session, target, me.id)
        if mine is not None:
            access_store.delete_row(session, mine)
        session.delete(transfer)
        if transfer.succession:
            # The cards the one who left wrote in it follow the deck (D-38).
            if isinstance(target, Deck):
                store.hand_cards(session, target.id, before, me.id)
            return
        access_store.grant(session, target, before, Right.OWN, by=me.id, now=now)
        _tell(session, [before], NotificationKind.TRANSFER_ACCEPTED, target, me.id, now)


def advance_transfers(context: Context, now: datetime) -> int:
    """Once a day: a deadline missed counts as a refusal; a suggestion left unanswered by the
    creator is offered (D-67)."""
    reply = timedelta(days=context.settings.transfer_creator_reply_days)
    moved = 0
    with context.database.write() as session:
        for transfer in store.overdue(session, now, now - reply):
            target = _target(session, transfer)
            if target is None:
                session.delete(transfer)
                continue
            moved += 1
            if transfer.candidate_id and transfer.succession:
                _next(context, session, transfer, target, now)
            elif transfer.candidate_id:
                _tell(
                    session,
                    [target.creator_id],
                    NotificationKind.TRANSFER_EXPIRED,
                    target,
                    transfer.candidate_id,
                    now,
                )
                _next(context, session, transfer, target, now)
            elif transfer.suggested_id:
                _ask(context, session, transfer, target, transfer.suggested_id, actor=None, now=now)
    return moved


def heirs_of(session: Session, target: Target, *, exclude: set[UUID]) -> list[UUID]:
    """In the order of succession, whoever can be offered the role (D-38)."""
    deck = session.get(Deck, target.deck_id) if isinstance(target, Card) else None
    paths = persons_on(session, target, deck)
    since: dict[UUID, datetime] = {}
    for grant in access_store.grants_on(session, target):
        if grant.user_id:
            since[grant.user_id] = grant.created_at
    moderators = store.moderators_of(session, target) if isinstance(target, Label) else {}
    heirs = [
        Heir(person, path.right, since.get(person) or moderators.get(person), person in moderators)
        for person, path in paths.items()
        if person not in exclude and account_store.is_account(session, person)
    ]
    return order_of_succession(heirs, label=isinstance(target, Label))


def _ask(
    context: Context,
    session: Session,
    transfer: Transfer,
    target: Target,
    heir: UUID,
    *,
    actor: UUID | None,
    now: datetime,
) -> None:
    days = context.settings.transfer_accept_days
    transfer.candidate_id = heir
    transfer.answer_by = now + timedelta(days=days)
    transfer.suggested_id = transfer.suggested_at = None
    session.flush()
    notify(
        session,
        [heir],
        NotificationKind.TRANSFER_OFFERED,
        actor=actor or target.creator_id,
        target=(Opens.TRANSFER, transfer.id),
        now=now,
        name=named(target),
        days=days,
    )


def _next(
    context: Context, session: Session, transfer: Transfer, target: Target, now: datetime
) -> None:
    """The one asked is never asked again; the next one is suggested to the creator, or the
    transfer ends and the creator keeps the role."""
    if transfer.candidate_id:
        transfer.tried = [*transfer.tried, str(transfer.candidate_id)]
    if transfer.succession:
        offer_in_succession(context, session, transfer, target, now)
        return
    tried = {UUID(id_) for id_ in transfer.tried}
    transfer.candidate_id = transfer.answer_by = None
    heirs = heirs_of(session, target, exclude=tried | {target.creator_id})
    if not heirs:
        _tell(session, [target.creator_id], NotificationKind.TRANSFER_ENDED, target, None, now)
        session.delete(transfer)
        return
    transfer.suggested_id, transfer.suggested_at = heirs[0], now


def offer_in_succession(
    context: Context,
    session: Session,
    transfer: Transfer,
    target: Target,
    now: datetime,
    *,
    first: UUID | None = None,
) -> None:
    """The one who left cannot answer: the next person is asked at once. When the list runs
    out, the object is erased like one that nobody else reaches (D-67, CA-86)."""
    tried = {UUID(id_) for id_ in transfer.tried}
    heirs = heirs_of(session, target, exclude=tried | {target.creator_id})
    if first in heirs:
        heirs.remove(first)
        heirs.insert(0, first)
    if not heirs:
        session.delete(transfer)
        store.erase_object(session, target)
        return
    days = context.settings.transfer_accept_days
    transfer.candidate_id, transfer.answer_by = heirs[0], now + timedelta(days=days)
    transfer.suggested_id = transfer.suggested_at = None
    session.flush()
    notify(
        session,
        [heirs[0]],
        NotificationKind.SUCCESSION_OFFERED,
        actor=None,
        target=(Opens.TRANSFER, transfer.id),
        now=now,
        name=named(target),
        days=days,
    )


def _mine(session: Session, me: User, kind: TargetKind, target_id: UUID) -> Target:
    target, _ = reached(session, me.id, kind, target_id, Right.READ)
    if target.creator_id != me.id:
        raise Forbidden
    return target


def _is_tag(session: Session, target: Target, now: datetime) -> bool:
    return isinstance(target, Label) and not access_store.is_shared(session, target, now)


def _check_tag(session: Session, creator: UUID, tag: Label) -> None:
    """The creator before keeps a right on it, so the tag becomes a folder: same rule as sharing
    it (D-39). Checked now, as the creator can put things in it after the offer (#43)."""
    try:
        check_content(session, creator, tag)
    except Refused:
        # To the one who accepts: they cannot see what the tag holds.
        raise Refused("transfer_label_holds_others") from None


def _target(session: Session, transfer: Transfer) -> Target | None:
    table = {TargetKind.DECK: Deck, TargetKind.CARD: Card, TargetKind.LABEL: Label}
    return session.get(table[TargetKind(transfer.target_kind)], transfer.target_id)


def _tell(
    session: Session,
    persons: list[UUID],
    kind: NotificationKind,
    target: Target,
    actor: UUID | None,
    now: datetime,
) -> None:
    notify(session, persons, kind, actor=actor, target=opens(target), now=now, name=named(target))
