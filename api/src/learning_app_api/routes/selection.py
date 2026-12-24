from typing import Annotated, Self
from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.cards.content import Kind
from learning_app_api.routes.errors import errors
from learning_app_api.routes.labels import Names
from learning_app_api.services import selection
from learning_app_api.services.context import Forbidden, NotFound

router = APIRouter(prefix="/selection")

# One request must stay short: the site sends the rest in others.
MAX_CARDS = 500
CardIds = Annotated[list[UUID], Field(min_length=1, max_length=MAX_CARDS)]


class Selected(BaseModel):
    card_ids: CardIds


class SelectedToMove(Selected):
    deck_id: UUID


class SelectedToLabel(Selected):
    names: Names


class CardCorrection(BaseModel):
    id: UUID
    kind: Kind
    front: str
    back: str
    new_meaning: bool = True
    version: int | None = None


class Corrections(BaseModel):
    cards: Annotated[list[CardCorrection], Field(min_length=1, max_length=MAX_CARDS)]


class RefusedCard(BaseModel):
    id: UUID
    code: str
    limit: int | None


class OutcomeAnswer(BaseModel):
    done: list[UUID]
    refused: list[RefusedCard]

    @classmethod
    def of(cls, outcome: selection.Outcome) -> Self:
        return cls(
            done=outcome.done,
            refused=[
                RefusedCard(id=card, code=code, limit=limit)
                for card, (code, limit) in outcome.refused.items()
            ],
        )


class Deleted(OutcomeAnswer):
    undo_seconds: int


class Reviewers(BaseModel):
    count: int


@router.post("/reviewers", responses=errors(Forbidden, NotFound))
def count_reviewers(context: CurrentContext, person: Visitor, cards: Selected) -> Reviewers:
    return Reviewers(count=selection.count_reviewers(context, person, cards.card_ids))


@router.post("/correct")
def correct(context: CurrentContext, person: Visitor, new: Corrections) -> OutcomeAnswer:
    corrections = [selection.Correction(**card.model_dump()) for card in new.cards]
    return OutcomeAnswer.of(selection.correct(context, person, corrections, now=now()))


@router.post("/delete")
def delete(context: CurrentContext, person: Visitor, cards: Selected) -> Deleted:
    outcome = OutcomeAnswer.of(selection.delete(context, person, cards.card_ids, now=now()))
    return Deleted(**outcome.model_dump(), undo_seconds=context.settings.card_undo_seconds)


@router.post("/restore")
def restore(context: CurrentContext, person: Visitor, cards: Selected) -> OutcomeAnswer:
    return OutcomeAnswer.of(selection.restore(context, person, cards.card_ids, now=now()))


@router.post("/move", responses=errors(Forbidden, NotFound))
def move(context: CurrentContext, person: Visitor, cards: SelectedToMove) -> OutcomeAnswer:
    return OutcomeAnswer.of(selection.move(context, person, cards.card_ids, cards.deck_id))


@router.post("/suspend")
def suspend(context: CurrentContext, person: Visitor, cards: Selected) -> OutcomeAnswer:
    return OutcomeAnswer.of(selection.suspend(context, person, cards.card_ids, now=now()))


@router.post("/label")
def label(context: CurrentContext, person: Visitor, cards: SelectedToLabel) -> OutcomeAnswer:
    return OutcomeAnswer.of(
        selection.label(context, person, cards.card_ids, cards.names, now=now())
    )
