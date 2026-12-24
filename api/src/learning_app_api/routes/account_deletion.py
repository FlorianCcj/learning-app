"""Deleting one's account, with a delay to change one's mind (D-38, D-80)."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, LeavingVisitor, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import account_deletion
from learning_app_api.services.context import AccountRequired, NotFound, Refused
from learning_app_api.services.sharing import TargetKind

router = APIRouter(prefix="/me/deletion")

_REFUSED = errors(AccountRequired, NotFound, Refused)


class HeirsAnswer(BaseModel):
    """`heirs`: in the order of succession; empty, the object will be erased."""

    model_config = ConfigDict(from_attributes=True)

    kind: TargetKind
    id: UUID
    name: str
    heirs: list[str]


class DeletionPreviewAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    erase_at: datetime | None
    days: int
    objects: list[HeirsAnswer]
    # Nobody else would deal with the reports: warned, not held back (D-161).
    last_admin: bool


class NewDeletion(BaseModel):
    """`designated`: "deck:<id>" or "label:<id>" -> the pseudonym chosen among the heirs."""

    designated: dict[str, str] = Field(default_factory=dict, max_length=10_000)


class DeletionAnswer(BaseModel):
    erase_at: datetime


@router.get("", responses=_REFUSED)
def preview(context: CurrentContext, person: LeavingVisitor) -> DeletionPreviewAnswer:
    """What will be handed over, to whom, and what will be erased."""
    found = account_deletion.preview(context, person, now=now())
    return DeletionPreviewAnswer.model_validate(found)


@router.put("", responses=_REFUSED)
def delete_account(context: CurrentContext, person: Visitor, new: NewDeletion) -> DeletionAnswer:
    """Signs out everywhere at once; signing in again before `erase_at` lets one cancel."""
    erase_at = account_deletion.delete_account(context, person, new.designated, now=now())
    return DeletionAnswer(erase_at=erase_at)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def cancel(context: CurrentContext, person: LeavingVisitor) -> None:
    account_deletion.cancel_deletion(context, person)
