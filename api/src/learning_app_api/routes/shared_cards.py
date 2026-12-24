from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.review.session import Mode
from learning_app_api.routes.decks import CardAnswer
from learning_app_api.routes.errors import errors
from learning_app_api.routes.review import ReviewAnswer, Size
from learning_app_api.services import review, shared_cards
from learning_app_api.services.context import AccountRequired

router = APIRouter(prefix="/shared-cards")


class SharedCardsAnswer(BaseModel):
    cards: list[CardAnswer]
    creators: dict[UUID, str]
    labels: dict[UUID, list[str]]
    in_review: bool


@router.get("", responses=errors())
def list_shared_cards(context: CurrentContext, person: Visitor) -> SharedCardsAnswer:
    """The cards given to me one by one, without their deck."""
    found = shared_cards.list_shared_cards(context, person, now=now())
    return SharedCardsAnswer(
        **vars(found) | {"cards": [CardAnswer.of(card) for card in found.cards]}
    )


@router.get("/review", responses=errors())
def open_shared_review(
    context: CurrentContext, person: Visitor, mode: Mode = Mode.DUE, size: Size = None
) -> ReviewAnswer:
    return ReviewAnswer.of(
        review.open_review(context, person, None, shared=True, mode=mode, size=size, now=now())
    )


@router.put("/review", status_code=status.HTTP_204_NO_CONTENT, responses=errors(AccountRequired))
def add_to_review(context: CurrentContext, person: Visitor) -> None:
    shared_cards.choose_shared_cards(context, person, True, now=now())


@router.delete("/review", status_code=status.HTTP_204_NO_CONTENT, responses=errors(AccountRequired))
def remove_from_review(context: CurrentContext, person: Visitor) -> None:
    shared_cards.choose_shared_cards(context, person, False, now=now())
