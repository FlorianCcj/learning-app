from collections.abc import Iterable
from datetime import date, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from learning_app_api.store.tables import Exam, ExamTarget


def add_exam(
    session: Session,
    person: UUID,
    name: str,
    exam_on: date,
    *,
    deck_ids: Iterable[UUID],
    label_ids: Iterable[UUID],
    now: datetime,
) -> Exam:
    exam = Exam(user_id=person, name=name, exam_on=exam_on, created_at=now)
    session.add(exam)
    session.flush()
    session.add_all(ExamTarget(exam_id=exam.id, deck_id=deck) for deck in deck_ids)
    session.add_all(ExamTarget(exam_id=exam.id, label_id=label) for label in label_ids)
    session.flush()
    return exam


def find_exam(session: Session, exam_id: UUID) -> Exam | None:
    return session.get(Exam, exam_id)


def exams_of(session: Session, person: UUID) -> list[Exam]:
    """The nearest first."""
    query = select(Exam).where(Exam.user_id == person).order_by(Exam.exam_on, Exam.id)
    return list(session.scalars(query))


def targets_of(session: Session, exam: Exam) -> tuple[list[UUID], list[UUID]]:
    """Decks, then labels."""
    rows = session.execute(
        select(ExamTarget.deck_id, ExamTarget.label_id)
        .where(ExamTarget.exam_id == exam.id)
        .order_by(ExamTarget.id)
    ).all()
    return [deck for deck, _ in rows if deck], [label for _, label in rows if label]
