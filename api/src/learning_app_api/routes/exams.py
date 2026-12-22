from dataclasses import asdict
from datetime import date
from typing import Annotated, Self
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.routes.review import ReviewAnswer, Size
from learning_app_api.routes.texts import Name
from learning_app_api.services import exams
from learning_app_api.services.context import AccountRequired, NotFound

router = APIRouter(prefix="/exams")

# One request must stay short (#50).
MAX_CHOSEN = 500
Chosen = Annotated[list[UUID], Field(max_length=MAX_CHOSEN)]


class ExamDraft(BaseModel):
    """A date, and the decks and labels to know on that day."""

    exam_on: date
    deck_ids: Chosen = []
    label_ids: Chosen = []


class NewExam(ExamDraft):
    name: Name


class CreatedExam(BaseModel):
    id: UUID


class LoadAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    card_count: int
    seen_count: int
    new_today: int
    known_today: int
    new_per_day: int
    known_per_day: int


class ExamPreview(BaseModel):
    days_left: int
    load: LoadAnswer


class ExamSummaryAnswer(BaseModel):
    """`days_left` is negative once the date has passed; then there is no load."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    exam_on: date
    days_left: int
    load: LoadAnswer | None


class ExamAnswer(ExamSummaryAnswer):
    decks: list[str]
    labels: list[str]


class ExamReviewAnswer(ReviewAnswer):
    """`counts.due`: what is left for today. `brought_back_after`: a card that its rhythm would
    bring back after this many days, or more, comes back before the exam."""

    brought_back_after: int | None

    @classmethod
    def of_exam(cls, opened: exams.ExamReview) -> Self:
        review = ReviewAnswer.of(opened.review)
        return cls(**dict(review), brought_back_after=opened.brought_back_after)


@router.get("")
def list_exams(context: CurrentContext, person: Visitor) -> list[ExamSummaryAnswer]:
    """The nearest first."""
    found = exams.list_exams(context, person, now=now())
    return [ExamSummaryAnswer.model_validate(exam) for exam in found]


@router.post("/preview", responses=errors(AccountRequired, NotFound))
def preview_exam(context: CurrentContext, person: Visitor, draft: ExamDraft) -> ExamPreview:
    """The work per day, before creating anything."""
    left, load = exams.preview_exam(context, person, **draft.model_dump(), now=now())
    return ExamPreview(days_left=left, load=LoadAnswer.model_validate(load))


@router.post("", status_code=status.HTTP_201_CREATED, responses=errors(AccountRequired, NotFound))
def create_exam(context: CurrentContext, person: Visitor, exam: NewExam) -> CreatedExam:
    return CreatedExam(id=exams.create_exam(context, person, **exam.model_dump(), now=now()))


@router.get("/{exam_id}", responses=errors(NotFound))
def read_exam(context: CurrentContext, person: Visitor, exam_id: UUID) -> ExamAnswer:
    found = exams.read_exam(context, person, exam_id, now=now())
    return ExamAnswer(**asdict(found.summary), decks=found.decks, labels=found.labels)


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound))
def delete_exam(context: CurrentContext, person: Visitor, exam_id: UUID) -> None:
    exams.delete_exam(context, person, exam_id)


@router.get("/{exam_id}/review", responses=errors(NotFound))
def open_exam(
    context: CurrentContext, person: Visitor, exam_id: UUID, size: Size = None
) -> ExamReviewAnswer:
    return ExamReviewAnswer.of_exam(exams.open_exam(context, person, exam_id, size=size, now=now()))
