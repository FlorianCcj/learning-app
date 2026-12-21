from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import class_tracking
from learning_app_api.services.class_tracking import Filters
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound

router = APIRouter()

_REFUSED = errors(AccountRequired, Forbidden, NotFound)


class Choice(BaseModel):
    value: bool


class ProgressAnswer(BaseModel):
    """Cards new, fragile and known (D-102). Never a grade (CA-79)."""

    model_config = ConfigDict(from_attributes=True)

    cards: int
    new: int
    fragile: int
    known: int


class DeckLineAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    deck_id: UUID
    name: str
    added: bool
    progress: ProgressAnswer
    last_review: date | None


class StudentLineAnswer(BaseModel):
    """`sharing` false: nothing else of them (D-115)."""

    model_config = ConfigDict(from_attributes=True)

    membership_id: UUID
    pseudonym: str
    name: str | None
    sharing: bool
    decks: list[DeckLineAnswer]
    progress: ProgressAnswer | None
    last_review: date | None


class GroupDeckAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class TrackingAnswer(BaseModel):
    """The totals are on the students shown who share (CA-78)."""

    model_config = ConfigDict(from_attributes=True)

    decks: list[GroupDeckAnswer]
    students: list[StudentLineAnswer]
    not_sharing: int
    progress: ProgressAnswer


class WeekAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    at: datetime
    progress: ProgressAnswer


class MyLineAnswer(BaseModel):
    """None: nobody teaches the group."""

    line: StudentLineAnswer | None


@router.put(
    "/groups/{group_id}/teaching", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def declare_teaching(
    context: CurrentContext, person: Visitor, group_id: UUID, choice: Choice
) -> None:
    """An owner declares teaching the group; never checked, members are told (D-108)."""
    class_tracking.declare_teaching(context, person, group_id, choice.value, now=now())


@router.put(
    "/groups/{group_id}/progress-sharing",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def share_progress(
    context: CurrentContext, person: Visitor, group_id: UUID, choice: Choice
) -> None:
    class_tracking.share_progress(context, person, group_id, choice.value, now=now())


@router.get("/groups/{group_id}/tracking", responses=_REFUSED)
def read_tracking(
    context: CurrentContext,
    person: Visitor,
    group_id: UUID,
    text: Annotated[str, Query(max_length=100)] = "",
    deck_id: UUID | None = None,
    added: bool | None = None,
    known_below: Annotated[int | None, Query(ge=1, le=100)] = None,
) -> TrackingAnswer:
    """To an owner who declared teaching only: never a moderator (CA-76)."""
    filters = Filters(text, deck_id, added, known_below)
    found = class_tracking.read_tracking(context, person, group_id, filters, now=now())
    return TrackingAnswer.model_validate(found)


@router.get("/groups/{group_id}/tracking/{membership_id}/weeks", responses=_REFUSED)
def student_weeks(
    context: CurrentContext, person: Visitor, group_id: UUID, membership_id: UUID
) -> list[WeekAnswer]:
    """Since they entered the group (CA-103)."""
    found = class_tracking.student_weeks(context, person, group_id, membership_id, now=now())
    return [WeekAnswer.model_validate(week) for week in found]


@router.get("/groups/{group_id}/tracking/me", responses=_REFUSED)
def my_line(context: CurrentContext, person: Visitor, group_id: UUID) -> MyLineAnswer:
    """What the teacher sees of me (D-108)."""
    found = class_tracking.my_line(context, person, group_id, now=now())
    return MyLineAnswer(line=found and StudentLineAnswer.model_validate(found))
