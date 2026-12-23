"""Reports and the moderation of the catalog (D-14, D-73). Whoever created the reported deck
never reads who reported it, nor what was written (CA-50), unless they are an administrator
(D-162)."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import reports
from learning_app_api.services.context import (
    AccountRequired,
    Conflict,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.reports import Category, Decision, State

router = APIRouter()

_REFUSED = errors(AccountRequired, Conflict, Forbidden, NotFound, Refused)
_TEXT = Field(max_length=reports.TEXT_MAX_CHARS * 2)


class NewReport(BaseModel):
    category: Category
    text: str = _TEXT


class ReportCreated(BaseModel):
    id: UUID


class Text(BaseModel):
    text: str = _TEXT


class NewState(BaseModel):
    state: State


class Removal(BaseModel):
    reason: str = _TEXT


class ReportCommentAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    by_admin: bool
    text: str
    created_at: datetime


class SentReportAnswer(BaseModel):
    """`reporter`: for administrators only."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    deck_id: UUID | None
    deck_name: str
    category: Category
    text: str
    state: State
    decision: Decision | None
    created_at: datetime
    comments: list[ReportCommentAnswer]
    reporter: str | None


class RemovalAnswer(BaseModel):
    """To who manages the deck and to administrators: the reason, never the reports."""

    model_config = ConfigDict(from_attributes=True)

    deck_id: UUID
    deck_name: str
    reason: str
    removed_at: datetime
    contest: str | None
    contested_at: datetime | None
    republish_allowed: bool


class RemovalRead(BaseModel):
    removal: RemovalAnswer | None


@router.post("/decks/{deck_id}/reports", status_code=status.HTTP_201_CREATED, responses=_REFUSED)
def report_deck(
    context: CurrentContext, person: Visitor, deck_id: UUID, new: NewReport
) -> ReportCreated:
    return ReportCreated(
        id=reports.report_deck(context, person, deck_id, new.category, new.text, now=now())
    )


@router.get("/me/reports", responses=_REFUSED)
def my_reports(context: CurrentContext, person: Visitor) -> list[SentReportAnswer]:
    return [SentReportAnswer.model_validate(r) for r in reports.my_reports(context, person)]


@router.post(
    "/reports/{report_id}/comments", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def comment(context: CurrentContext, person: Visitor, report_id: UUID, new: Text) -> None:
    reports.comment(context, person, report_id, new.text, now=now())


@router.get("/moderation/reports", responses=_REFUSED)
def list_reports(
    context: CurrentContext, person: Visitor, open_only: bool = True
) -> list[SentReportAnswer]:
    """Administrators only (CA-98)."""
    found = reports.list_reports(context, person, open_only=open_only)
    return [SentReportAnswer.model_validate(r) for r in found]


@router.put(
    "/moderation/reports/{report_id}/state",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def set_state(context: CurrentContext, person: Visitor, report_id: UUID, new: NewState) -> None:
    reports.set_state(context, person, report_id, new.state, now=now())


@router.post(
    "/moderation/decks/{deck_id}/removal",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def remove_deck(context: CurrentContext, person: Visitor, deck_id: UUID, new: Removal) -> None:
    reports.remove_deck(context, person, deck_id, new.reason, now=now())


@router.get("/moderation/removals", responses=_REFUSED)
def list_removals(context: CurrentContext, person: Visitor) -> list[RemovalAnswer]:
    return [RemovalAnswer.model_validate(r) for r in reports.list_removals(context, person)]


@router.put(
    "/moderation/decks/{deck_id}/republish",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def allow_republish(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    reports.allow_republish(context, person, deck_id, now=now())


@router.get("/decks/{deck_id}/removal", responses=_REFUSED)
def read_removal(context: CurrentContext, person: Visitor, deck_id: UUID) -> RemovalRead:
    found = reports.read_removal(context, person, deck_id)
    return RemovalRead(removal=found and RemovalAnswer.model_validate(found))


@router.post(
    "/decks/{deck_id}/removal/contest",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def contest(context: CurrentContext, person: Visitor, deck_id: UUID, new: Text) -> None:
    reports.contest(context, person, deck_id, new.text, now=now())
