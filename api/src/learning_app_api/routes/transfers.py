"""Handing over the role of creator (D-21, D-67)."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import transfers
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound, Refused
from learning_app_api.services.sharing import TargetKind

router = APIRouter()

_REFUSED = errors(AccountRequired, Forbidden, NotFound, Refused)


class NewTransfer(BaseModel):
    """`to`: the exact pseudonym of an account."""

    to: str = Field(max_length=100)


class TransferAnswer(BaseModel):
    """`offered_at`: when the role goes on its own to the person suggested."""

    model_config = ConfigDict(from_attributes=True)

    candidate: str | None
    answer_by: datetime | None
    suggested: str | None
    offered_at: datetime | None


class TransferRead(BaseModel):
    transfer: TransferAnswer | None


class OfferAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    kind: TargetKind
    target_id: UUID
    name: str
    creator: str | None
    answer_by: datetime


class Answer(BaseModel):
    accept: bool


@router.put(
    "/transfers/{kind}/{target_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def offer(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID, new: NewTransfer
) -> None:
    transfers.offer(context, person, kind, target_id, new.to, now=now())


@router.get("/transfers/{kind}/{target_id}", responses=_REFUSED)
def read_transfer(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID
) -> TransferRead:
    found = transfers.read_transfer(context, person, kind, target_id)
    return TransferRead(transfer=found and TransferAnswer.model_validate(found))


@router.delete(
    "/transfers/{kind}/{target_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def cancel(context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID) -> None:
    transfers.cancel(context, person, kind, target_id, now=now())


@router.get("/me/transfers", responses=_REFUSED)
def my_offers(context: CurrentContext, person: Visitor) -> list[OfferAnswer]:
    return [OfferAnswer.model_validate(o) for o in transfers.my_offers(context, person, now=now())]


@router.post(
    "/transfers/{transfer_id}/answer",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def answer(context: CurrentContext, person: Visitor, transfer_id: UUID, new: Answer) -> None:
    transfers.answer(context, person, transfer_id, accept=new.accept, now=now())
