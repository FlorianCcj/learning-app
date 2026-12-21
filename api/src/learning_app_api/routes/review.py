from datetime import datetime, timedelta
from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.cards.content import FRONT
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Mode
from learning_app_api.routes.errors import errors
from learning_app_api.services import review
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound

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
    """`part`: what the card asks this time. A card can ask several things (D-147)."""

    id: UUID
    part: str
    # Null: a card shared alone.
    deck_name: str | None
    front: str
    back: str
    # Shown with the answer, never before (D-92).
    extra: str
    returns: Returns
    again_at: datetime | None

    @classmethod
    def of(cls, card: review.ReviewCard) -> Self:
        waits = {grade.name.lower(): Wait.of(wait) for grade, wait in card.returns.items()}
        return cls(
            id=card.id,
            part=card.part,
            deck_name=card.deck_name,
            front=card.faces.question,
            back=card.faces.answer,
            extra=card.faces.extra,
            returns=Returns(**waits),
            again_at=card.again_at,
        )


class NextReturn(BaseModel):
    days: int
    count: int


class CountsAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    due: int
    new: int
    fragile: int
    known: int
    suspended: int


class ReviewAnswer(BaseModel):
    cards: list[ReviewCardAnswer]
    next_return: NextReturn | None
    first_time: bool
    counts: CountsAnswer
    new_cards_per_session: int

    @classmethod
    def of(cls, opened: review.Review) -> Self:
        following = opened.next_return
        return cls(
            cards=[ReviewCardAnswer.of(card) for card in opened.cards],
            next_return=NextReturn(days=following[0], count=following[1]) if following else None,
            first_time=opened.first_time,
            counts=CountsAnswer.model_validate(opened.counts),
            new_cards_per_session=opened.new_cards_per_session,
        )


class DeckProgressAnswer(BaseModel):
    """Without `id` nor `name`: the cards shared with me one by one."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID | None
    name: str | None
    card_count: int
    counts: CountsAnswer


class OverviewAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    decks: list[DeckProgressAnswer]
    new_cards_per_session: int


SESSION_MAX_CARDS = 1000
Size = Annotated[int | None, Query(ge=1, le=SESSION_MAX_CARDS)]


class ReviewSettings(BaseModel):
    new_cards_per_session: int = Field(ge=1, le=SESSION_MAX_CARDS)


YEAR = 366 * 24 * 3600


class NewRating(BaseModel):
    # Chosen by the browser: the same rating sent twice counts once (D-101).
    id: UUID
    card_id: UUID
    part: str = FRONT
    grade: GradeName
    # How long ago, when it could not be sent at once. An age rather than a time: the clock of
    # the device can be wrong.
    age_seconds: int = Field(default=0, ge=0, le=YEAR)


@router.get("/review", responses=errors())
def open_review(
    context: CurrentContext, person: Visitor, mode: Mode = Mode.DUE, size: Size = None
) -> ReviewAnswer:
    """All my decks at once. Without `size`, every card."""
    return ReviewAnswer.of(
        review.open_review(context, person, None, mode=mode, size=size, now=now())
    )


@router.get("/decks/{deck_id}/review", responses=errors(NotFound))
def open_deck_review(
    context: CurrentContext,
    person: Visitor,
    deck_id: UUID,
    mode: Mode = Mode.DUE,
    size: Size = None,
) -> ReviewAnswer:
    return ReviewAnswer.of(
        review.open_review(context, person, deck_id, mode=mode, size=size, now=now())
    )


@router.get("/labels/{label_id}/review", responses=errors(NotFound))
def open_label_review(
    context: CurrentContext,
    person: Visitor,
    label_id: UUID,
    mode: Mode = Mode.DUE,
    size: Size = None,
) -> ReviewAnswer:
    """The cards that carry the label, or whose deck carries it."""
    return ReviewAnswer.of(
        review.open_review(
            context, person, None, label_id=label_id, mode=mode, size=size, now=now()
        )
    )


@router.get("/review/decks")
def overview(context: CurrentContext, person: Visitor) -> OverviewAnswer:
    """Where I am in each deck."""
    return OverviewAnswer.model_validate(review.overview(context, person, now=now()))


@router.put(
    "/review/settings",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired),
)
def change_settings(context: CurrentContext, person: Visitor, settings: ReviewSettings) -> None:
    review.set_new_cards_per_session(context, person, settings.new_cards_per_session)


@router.put(
    "/cards/{card_id}/suspension",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(NotFound),
)
def suspend_card(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    review.suspend_card(context, person, card_id, now=now())


@router.delete(
    "/cards/{card_id}/suspension",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(NotFound),
)
def resume_card(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    review.resume_card(context, person, card_id)


@router.put(
    "/cards/{card_id}/suspension-for-all",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def suspend_for_all(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    review.suspend_for_all(context, person, card_id, now=now())


@router.delete(
    "/cards/{card_id}/suspension-for-all",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def resume_for_all(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    review.resume_for_all(context, person, card_id)


@router.delete(
    "/cards/{card_id}/progress",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(NotFound),
)
def reset_card(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    review.reset_card(context, person, card_id)


@router.post("/ratings", responses=errors(NotFound))
def rate_card(context: CurrentContext, person: Visitor, rating: NewRating) -> ReviewCardAnswer:
    card = review.rate_card(
        context,
        person,
        rating.id,
        card_id=rating.card_id,
        part=rating.part,
        grade=Grade[rating.grade.name],
        age=timedelta(seconds=rating.age_seconds),
        now=now(),
    )
    return ReviewCardAnswer.of(card)


@router.delete("/ratings/{rating_id}", responses=errors(NotFound))
def undo_rating(context: CurrentContext, person: Visitor, rating_id: UUID) -> ReviewCardAnswer:
    return ReviewCardAnswer.of(review.undo_rating(context, person, rating_id, now=now()))
