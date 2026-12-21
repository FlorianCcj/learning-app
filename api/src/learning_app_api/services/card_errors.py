"""Telling those who can correct a card that it is wrong (D-106)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Content
from learning_app_api.domain.cards.text import clean_text
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.access import persons_on, readable_card, require_account
from learning_app_api.services.context import Context, Forbidden, NotFound
from learning_app_api.services.notifications import Opens, named, notify, opens
from learning_app_api.services.text import accepted
from learning_app_api.store import access as access_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import notifications as store


@dataclass(frozen=True)
class CardError:
    id: UUID
    card_id: UUID
    content: Content
    message: str
    # The pseudonym of who wrote it.
    author: str | None
    closed: bool


def report_error(
    context: Context, person: UUID | None, card_id: UUID, message: str, *, now: datetime
) -> None:
    limit = context.settings.card_error_max_chars
    message = accepted(clean_text, "message", message, limit)
    with context.database.write() as session:
        me = require_account(session, person)
        card, deck = readable_card(session, person, card_id)
        if deck.erase_at:
            raise Forbidden("deck_being_deleted")
        report = store.add_error(session, card.id, me.id, message, now=now)
        editors = [
            someone
            for someone, path in persons_on(session, card, deck).items()
            if path.right >= Right.EDIT
        ]
        target = Opens.CARD_ERROR, report.id
        notify(
            session,
            editors,
            NotificationKind.CARD_ERROR,
            actor=me.id,
            target=target,
            now=now,
            name=named(card),
        )


def read_error(context: Context, person: UUID | None, report_id: UUID) -> CardError:
    """For those who can correct the card."""
    with context.database.read() as session:
        report = store.find_error(session, report_id)
        if report is None:
            raise NotFound("card_error_not_found")
        card, _ = readable_card(session, person, report.card_id, Right.EDIT)
        author = access_store.pseudonyms(session, [report.author_id]).get(report.author_id)
        content = deck_store.content_of(card)
        closed = report.closed_at is not None
        return CardError(report.id, card.id, content, report.message, author, closed)


def close_error(
    context: Context, person: UUID | None, report_id: UUID, *, fixed: bool, now: datetime
) -> None:
    """The author is told once, whatever the answer."""
    with context.database.write() as session:
        report = store.find_error(session, report_id)
        if report is None:
            raise NotFound("card_error_not_found")
        card, _ = readable_card(session, person, report.card_id, Right.EDIT)
        if report.closed_at is not None:
            return
        report.closed_at = now
        notify(
            session,
            [report.author_id],
            NotificationKind.CARD_ERROR_FIXED if fixed else NotificationKind.CARD_ERROR_CLOSED,
            actor=person,
            target=opens(card),
            now=now,
            name=named(card),
        )
