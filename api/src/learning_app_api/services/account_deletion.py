"""Deleting one's account (D-38, D-67, D-80). First a delay to change one's mind: signed out
everywhere, the account can only cancel. Then its progress and personal details are erased,
and each object it created is offered to the next person in the order of succession; one that
nobody else reaches is erased. Copies made by others stay."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.services.access import require_account
from learning_app_api.services.administrators import is_last_admin
from learning_app_api.services.context import Context, NotFound, Refused
from learning_app_api.services.notifications import named
from learning_app_api.services.sharing import TargetKind
from learning_app_api.services.transfers import heirs_of, offer_in_succession
from learning_app_api.store import access as access_store
from learning_app_api.store import account_deletions as store
from learning_app_api.store import sessions as session_store
from learning_app_api.store import transfers as transfer_store
from learning_app_api.store.tables import Card, Deck, Label


@dataclass(frozen=True)
class Heirs:
    kind: TargetKind
    id: UUID
    name: str
    # In the order of succession; empty: the object will be erased.
    heirs: list[str]


@dataclass(frozen=True)
class DeletionPreview:
    """What will be handed over, to whom, and what will be erased: one confirmation (D-38)."""

    erase_at: datetime | None
    days: int
    objects: list[Heirs]
    # Nobody else would deal with the reports (D-161).
    last_admin: bool


def preview(context: Context, person: UUID | None, *, now: datetime) -> DeletionPreview:
    with context.database.read() as session:
        me = require_account(session, person)
        pending = store.find(session, me.id)
        objects = [
            Heirs(
                kind,
                target.id,
                named(target),
                _names(session, heirs_of(session, target, exclude={me.id})),
            )
            for kind, target in _created(session, me.id)
        ]
        return DeletionPreview(
            pending.erase_at if pending else None,
            context.settings.account_deletion_days,
            objects,
            last_admin=is_last_admin(session, me),
        )


def delete_account(
    context: Context, person: UUID | None, designated: dict[str, str], *, now: datetime
) -> datetime:
    """`designated`: "deck:<id>" -> the pseudonym chosen, among the heirs shown."""
    with context.database.write() as session:
        me = require_account(session, person)
        chosen: dict[str, str] = {}
        created = {f"{kind}:{target.id}": target for kind, target in _created(session, me.id)}
        for key, pseudonym in designated.items():
            target = created.get(key)
            if target is None:
                raise NotFound("not_found")
            heirs = heirs_of(session, target, exclude={me.id})
            names = _names(session, heirs)
            if pseudonym not in names:
                raise Refused("heir_not_possible")
            chosen[key] = str(heirs[names.index(pseudonym)])
        erase_at = now + timedelta(days=context.settings.account_deletion_days)
        store.ask(session, me.id, chosen, now=now, erase_at=erase_at)
        session_store.sign_out_everywhere(session, me.id)
        return erase_at


def cancel_deletion(context: Context, person: UUID | None) -> None:
    """Before the end of the delay: nothing was erased nor handed over (CA-55)."""
    with context.database.write() as session:
        me = require_account(session, person)
        if not store.cancel(session, me.id):
            raise NotFound("deletion_not_found")


def is_pending(context: Context, person: UUID) -> bool:
    with context.database.read() as session:
        return store.find(session, person) is not None


def erase_accounts(context: Context, now: datetime) -> int:
    """Once a day, the accounts whose delay is over."""
    done = 0
    for person in _due(context, now):
        with context.database.write() as session:
            _erase(context, session, person, now)
        done += 1
    return done


def _due(context: Context, now: datetime) -> list[UUID]:
    with context.database.read() as session:
        return store.due(session, now)


def _erase(context: Context, session: Session, person: UUID, now: datetime) -> None:
    deletion = store.find(session, person)
    designated = deletion.designated if deletion else {}
    created = _created(session, person)
    store.erase_personal_rows(session, person)
    for kind, target in created:
        transfer = transfer_store.find(session, kind, target.id) or transfer_store.start(
            session, kind, target.id, now=now
        )
        transfer.succession, transfer.tried = True, []
        wanted = designated.get(f"{kind}:{target.id}")
        offer_in_succession(
            context, session, transfer, target, now, first=UUID(wanted) if wanted else None
        )
    store.hand_cards_to_deck_creators(session, person)
    store.make_tombstone(session, person)


def _created(session: Session, person: UUID) -> list[tuple[TargetKind, Deck | Label | Card]]:
    return [
        *((TargetKind.DECK, deck) for deck in store.decks_created_by(session, person)),
        *((TargetKind.LABEL, label) for label in store.labels_created_by(session, person)),
    ]


def _names(session: Session, persons: list[UUID]) -> list[str]:
    names = access_store.pseudonyms(session, persons)
    return [names[person] for person in persons if person in names]
