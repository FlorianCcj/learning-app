"""Reports, their comments and the decks taken out of the catalog. Decides nothing."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import Session

from learning_app_api.store.tables import CatalogRemoval, Deck, Report, ReportComment, User

OPEN = ("sent", "in_progress")


def add_report(
    session: Session, deck: Deck, reporter: UUID, category: str, text: str, *, now: datetime
) -> Report:
    report = Report(
        deck_id=deck.id,
        deck_name=deck.name,
        deck_creator_id=deck.creator_id,
        former_creator_ids=deck.former_creator_ids,
        reporter_id=reporter,
        category=category,
        text=text,
        state="sent",
        created_at=now,
    )
    session.add(report)
    session.flush()
    return report


def find_report(session: Session, report_id: UUID) -> Report | None:
    return session.get(Report, report_id)


def reports_by(session: Session, person: UUID) -> list[Report]:
    return list(
        session.scalars(
            select(Report).where(Report.reporter_id == person).order_by(Report.created_at.desc())
        )
    )


def all_reports(session: Session, *, open_only: bool, seen_by: UUID) -> list[Report]:
    """Without the reports on the decks that `seen_by` created, even once handed over or gone
    (D-73, D-151)."""
    mine = select(Deck.id).where(Deck.creator_id == seen_by)
    query = (
        select(Report)
        .where(or_(Report.deck_id.is_(None), Report.deck_id.not_in(mine)))
        .where(or_(Report.deck_creator_id.is_(None), Report.deck_creator_id != seen_by))
        .order_by(Report.created_at)
    )
    if open_only:
        query = query.where(Report.state.in_(OPEN))
    return [
        report for report in session.scalars(query) if str(seen_by) not in report.former_creator_ids
    ]


def reporters(session: Session) -> list[User]:
    return list(session.scalars(select(User).where(User.id.in_(select(Report.reporter_id)))))


def open_reports_on(session: Session, deck_id: UUID) -> list[Report]:
    return list(
        session.scalars(select(Report).where(Report.deck_id == deck_id, Report.state.in_(OPEN)))
    )


def add_comment(session: Session, report_id: UUID, *, by_admin: bool, text: str, now: datetime):
    session.add(ReportComment(report_id=report_id, by_admin=by_admin, text=text, created_at=now))


def comments_on(session: Session, report_id: UUID) -> list[ReportComment]:
    return list(
        session.scalars(
            select(ReportComment)
            .where(ReportComment.report_id == report_id)
            .order_by(ReportComment.created_at, ReportComment.id)
        )
    )


def remove(session: Session, deck_id: UUID, reason: str, *, now: datetime) -> None:
    """A new removal replaces the one before: it can be contested again."""
    session.merge(
        CatalogRemoval(
            deck_id=deck_id,
            reason=reason,
            removed_at=now,
            contest=None,
            contested_at=None,
            republish_allowed=False,
        )
    )


def find_removal(session: Session, deck_id: UUID) -> CatalogRemoval | None:
    return session.get(CatalogRemoval, deck_id)


def removals(session: Session) -> list[CatalogRemoval]:
    return list(session.scalars(select(CatalogRemoval).order_by(CatalogRemoval.removed_at)))


def delete_decided_before(session: Session, before: datetime) -> int:
    return session.execute(
        delete(Report).where(Report.decided_at.is_not(None), Report.decided_at < before)
    ).rowcount


def follow_creator(session: Session, deck: Deck, before: UUID) -> None:
    """The reports on a deck follow its role of creator: hidden from whoever holds it (#37), or
    held it (#54)."""
    deck.former_creator_ids = [*deck.former_creator_ids, str(before)]
    session.execute(
        update(Report)
        .where(Report.deck_id == deck.id)
        .values(deck_creator_id=deck.creator_id, former_creator_ids=deck.former_creator_ids)
    )
