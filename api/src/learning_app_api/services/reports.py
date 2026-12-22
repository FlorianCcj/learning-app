"""Reports on public decks, and the catalog's moderation (D-14, D-73). Administrators are named
by the configuration; it is the only role of the instance and gives no right on private decks.
The creator of a reported deck never learns who reported it, nor reads what was written."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.text import clean_text
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import reached_deck, require_account
from learning_app_api.services.context import Conflict, Context, Forbidden, NotFound, Refused
from learning_app_api.services.notifications import named, notify, opens
from learning_app_api.services.text import accepted
from learning_app_api.store import catalog as catalog_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import reports as store
from learning_app_api.store.tables import Deck, Report, User

# Long enough for a reason, short enough to read.
TEXT_MAX_CHARS = 2000


class Category(StrEnum):
    ILLEGAL = "illegal"
    OFF_TOPIC = "off_topic"
    COPYRIGHT = "copyright"
    OTHER = "other"


class State(StrEnum):
    SENT = "sent"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Decision(StrEnum):
    REMOVED = "removed"
    KEPT = "kept"


@dataclass(frozen=True)
class Comment:
    by_admin: bool
    text: str
    created_at: datetime


@dataclass(frozen=True)
class SentReport:
    id: UUID
    deck_id: UUID | None
    deck_name: str
    category: Category
    text: str
    state: State
    decision: Decision | None
    created_at: datetime
    comments: list[Comment]
    # For administrators only: who sent it.
    reporter: str | None = None


@dataclass(frozen=True)
class Removal:
    deck_id: UUID
    deck_name: str
    reason: str
    removed_at: datetime
    contest: str | None
    contested_at: datetime | None
    republish_allowed: bool


def is_admin(context: Context, user: User | None) -> bool:
    return bool(user and user.google_id and user.google_id in context.settings.admins)


def report_deck(
    context: Context,
    person: UUID | None,
    deck_id: UUID,
    category: Category,
    text: str,
    *,
    now: datetime,
) -> UUID:
    """A public deck only, by an account that is not its creator."""
    text = accepted(clean_text, "text", text, TEXT_MAX_CHARS)
    with context.database.write() as session:
        me = require_account(session, person)
        deck, _ = reached_deck(session, me.id, deck_id)
        if catalog_store.find_publication(session, deck.id) is None or deck.creator_id == me.id:
            raise Refused("deck_not_public")
        return store.add_report(session, deck, me.id, category, text, now=now).id


def my_reports(context: Context, person: UUID | None) -> list[SentReport]:
    with context.database.read() as session:
        me = require_account(session, person)
        return [_sent(session, report) for report in store.reports_by(session, me.id)]


def comment(
    context: Context, person: UUID | None, report_id: UUID, text: str, *, now: datetime
) -> None:
    """By whoever sent it, even once done; or by an administrator, who tells them (D-73)."""
    text = accepted(clean_text, "text", text, TEXT_MAX_CHARS)
    with context.database.write() as session:
        me = require_account(session, person)
        report = store.find_report(session, report_id)
        admin = is_admin(context, me)
        if report is None or (report.reporter_id != me.id and not admin):
            raise NotFound("report_not_found")
        if report.reporter_id != me.id:
            _not_on_my_deck(session, me, report)
        store.add_comment(
            session, report.id, by_admin=report.reporter_id != me.id, text=text, now=now
        )
        if report.reporter_id != me.id:
            _tell(session, report, NotificationKind.REPORT_ANSWERED, now)


def list_reports(context: Context, person: UUID | None, *, open_only: bool) -> list[SentReport]:
    """Administrators only (CA-98)."""
    with context.database.read() as session:
        admin = _admin(context, session, person)
        names = {user.id: user.pseudonym or "" for user in store.reporters(session)}
        return [
            _sent(session, report, names.get(report.reporter_id))
            for report in store.all_reports(session, open_only=open_only, seen_by=admin.id)
        ]


def set_state(
    context: Context,
    person: UUID | None,
    report_id: UUID,
    state: State,
    *,
    now: datetime,
) -> None:
    """In progress, done and kept, or open again. Removing goes through `remove_deck`."""
    with context.database.write() as session:
        admin = _admin(context, session, person)
        report = store.find_report(session, report_id)
        if report is None:
            raise NotFound("report_not_found")
        _not_on_my_deck(session, admin, report)
        report.state = state
        report.decision = Decision.KEPT if state is State.DONE else None
        report.decided_at = now if state is State.DONE else None
        _tell(session, report, NotificationKind.REPORT_UPDATED, now)


def remove_deck(
    context: Context, person: UUID | None, deck_id: UUID, reason: str, *, now: datetime
) -> None:
    """Private at once; those who added it lose it. The creator gets the reason (D-73)."""
    reason = accepted(clean_text, "reason", reason, TEXT_MAX_CHARS)
    with context.database.write() as session:
        admin = _admin(context, session, person)
        deck = deck_store.find_deck(session, deck_id)
        if deck is None or catalog_store.find_publication(session, deck.id) is None:
            raise NotFound("deck_not_found")
        _not_mine(admin, deck)
        catalog_store.unpublish(session, deck.id, None)
        notify(
            session,
            catalog_store.adders_of(session, deck.id),
            NotificationKind.DECK_PRIVATE,
            actor=admin.id,
            now=now,
            name=named(deck),
        )
        store.remove(session, deck.id, reason, now=now)
        notify(
            session,
            [deck.creator_id],
            NotificationKind.CATALOG_REMOVED,
            actor=None,
            target=opens(deck),
            now=now,
            name=named(deck),
        )
        for report in store.open_reports_on(session, deck.id):
            report.state, report.decision, report.decided_at = State.DONE, Decision.REMOVED, now
            _tell(session, report, NotificationKind.REPORT_UPDATED, now)


def read_removal(context: Context, person: UUID | None, deck_id: UUID) -> Removal | None:
    """To who manages the deck, and to administrators: never the reports themselves."""
    with context.database.read() as session:
        me = require_account(session, person)
        if not is_admin(context, me):
            reached_deck(session, me.id, deck_id, at_least=Right.MANAGE)
        found = store.find_removal(session, deck_id)
        return found and _removal(session, found)


def contest(
    context: Context, person: UUID | None, deck_id: UUID, text: str, *, now: datetime
) -> None:
    """Once, by its creator (CA-97)."""
    text = accepted(clean_text, "text", text, TEXT_MAX_CHARS)
    with context.database.write() as session:
        me = require_account(session, person)
        deck, _ = reached_deck(session, me.id, deck_id)
        removal = store.find_removal(session, deck.id)
        if removal is None or deck.creator_id != me.id:
            raise NotFound("removal_not_found")
        if removal.contested_at is not None:
            raise Conflict("already_contested")
        removal.contest, removal.contested_at = text, now


def list_removals(context: Context, person: UUID | None) -> list[Removal]:
    with context.database.read() as session:
        _admin(context, session, person)
        return [_removal(session, found) for found in store.removals(session)]


def allow_republish(context: Context, person: UUID | None, deck_id: UUID, *, now: datetime) -> None:
    with context.database.write() as session:
        admin = _admin(context, session, person)
        removal = store.find_removal(session, deck_id)
        deck = deck_store.find_deck(session, deck_id)
        if removal is None or deck is None:
            raise NotFound("removal_not_found")
        _not_mine(admin, deck)
        removal.republish_allowed = True


def may_publish(session: Session, deck_id: UUID) -> bool:
    """A deck taken out of the catalog comes back only with an administrator's consent."""
    removal = store.find_removal(session, deck_id)
    return removal is None or removal.republish_allowed


def delete_old_reports(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        return store.delete_decided_before(
            session, now - timedelta(days=context.settings.report_days)
        )


def _admin(context: Context, session: Session, person: UUID | None) -> User:
    me = require_account(session, person)
    if not is_admin(context, me):
        raise Forbidden
    return me


def _not_on_my_deck(session: Session, admin: User, report: Report) -> None:
    """An administrator who created the deck never sees who reported it, nor what (D-73):
    another administrator deals with it (#27)."""
    deck = report.deck_id and deck_store.find_deck(session, report.deck_id)
    creators = {report.deck_creator_id, deck and deck.creator_id}
    if admin.id in creators or str(admin.id) in report.former_creator_ids:
        raise NotFound("report_not_found")


def _tell(session: Session, report: Report, kind: NotificationKind, now: datetime) -> None:
    notify(session, [report.reporter_id], kind, actor=None, now=now, name=report.deck_name)


def _sent(session: Session, report: Report, reporter: str | None = None) -> SentReport:
    return SentReport(
        report.id,
        report.deck_id,
        report.deck_name,
        Category(report.category),
        report.text,
        State(report.state),
        Decision(report.decision) if report.decision else None,
        report.created_at,
        [Comment(c.by_admin, c.text, c.created_at) for c in store.comments_on(session, report.id)],
        reporter,
    )


def _removal(session: Session, found) -> Removal:
    deck = deck_store.find_deck(session, found.deck_id)
    return Removal(
        found.deck_id,
        deck.name if deck else "",
        found.reason,
        found.removed_at,
        found.contest,
        found.contested_at,
        found.republish_allowed,
    )


def _not_mine(admin: User, deck: Deck) -> None:
    """Whoever has, or had, the role of creator leaves its moderation to another administrator:
    removing it would close its reports (D-151)."""
    if deck.creator_id == admin.id or str(admin.id) in deck.former_creator_ids:
        raise Forbidden
