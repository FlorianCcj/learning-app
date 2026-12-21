from datetime import datetime, timedelta
from enum import StrEnum
from typing import Literal, Self
from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.routes.errors import errors
from learning_app_api.services import review
from learning_app_api.services.context import NotFound

router = APIRouter()


class GradeName(StrEnum):
    AGAIN = "again"
    HARD = "hard"
    GOOD = "good"
    EASY = "easy"


class Wait(BaseModel):
    unit: Literal["minute", "day"]
    count: int

    @classmethod
    def of(cls, wait: timedelta) -> Self:
        if wait.days:
            return cls(unit="day", count=wait.days)
        return cls(unit="minute", count=wait.seconds // 60)


class Returns(BaseModel):
    again: Wait
    hard: Wait
    good: Wait
    easy: Wait


class ReviewCardAnswer(BaseModel):
    id: UUID
    front: str
    back: str
    returns: Returns
    again_at: datetime | None

    @classmethod
    def of(cls, card: review.ReviewCard) -> Self:
        waits = {grade.name.lower(): Wait.of(wait) for grade, wait in card.returns.items()}
        return cls(
            id=card.id,
            front=card.front,
            back=card.back,
            returns=Returns(**waits),
            again_at=card.again_at,
        )


class NextReturn(BaseModel):
    days: int
    count: int


class ReviewAnswer(BaseModel):
    cards: list[ReviewCardAnswer]
    next_return: NextReturn | None
    first_time: bool


class NewRating(BaseModel):
    # Chosen by the browser: the same rating sent twice counts once (D-101).
    id: UUID
    card_id: UUID
    grade: GradeName


@router.get("/decks/{deck_id}/review", responses=errors(NotFound))
def open_review(context: CurrentContext, person: Visitor, deck_id: UUID) -> ReviewAnswer:
    opened = review.open_review(context, person, deck_id, now=now())
    following = opened.next_return
    return ReviewAnswer(
        cards=[ReviewCardAnswer.of(card) for card in opened.cards],
        next_return=NextReturn(days=following[0], count=following[1]) if following else None,
        first_time=opened.first_time,
    )


@router.post("/ratings", responses=errors(NotFound))
def rate_card(context: CurrentContext, person: Visitor, rating: NewRating) -> ReviewCardAnswer:
    card = review.rate_card(
        context,
        person,
        rating.id,
        card_id=rating.card_id,
        grade=Grade[rating.grade.name],
        now=now(),
    )
    return ReviewCardAnswer.of(card)


@router.delete("/ratings/{rating_id}", responses=errors(NotFound))
def undo_rating(context: CurrentContext, person: Visitor, rating_id: UUID) -> ReviewCardAnswer:
    return ReviewCardAnswer.of(review.undo_rating(context, person, rating_id, now=now()))
