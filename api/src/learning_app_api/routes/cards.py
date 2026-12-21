from dataclasses import asdict
from uuid import UUID

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, Visitor, anyone
from learning_app_api.auth.session import now
from learning_app_api.domain.cards.content import Kind
from learning_app_api.routes.errors import errors
from learning_app_api.services import decks
from learning_app_api.services.context import Conflict, Forbidden, NotFound

router = APIRouter(prefix="/cards")


class CardDraft(BaseModel):
    kind: Kind
    front: str
    back: str


class FacesAnswer(BaseModel):
    question: str
    answer: str
    extra: str


class CardToEditAnswer(BaseModel):
    id: UUID
    deck_id: UUID
    kind: Kind
    front: str
    back: str
    # How many people would start over.
    reviewers: int
    version: int


class CardChange(CardDraft):
    # False: a minor correction, everyone keeps their progress (D-51).
    new_meaning: bool = True
    # The one that was shown. Refused if the card changed since.
    version: int | None = None


@router.post("/preview", responses=errors(), dependencies=[Depends(anyone)])
def preview_card(context: CurrentContext, draft: CardDraft) -> list[FacesAnswer]:
    """What the card will ask. Nothing is saved."""
    faces = decks.preview_card(context, draft.kind, draft.front, draft.back)
    return [FacesAnswer(**asdict(one)) for one in faces]


@router.get("/{card_id}", responses=errors(NotFound))
def read_card(context: CurrentContext, person: Visitor, card_id: UUID) -> CardToEditAnswer:
    card = decks.read_card(context, person, card_id)
    return CardToEditAnswer(
        id=card.id,
        deck_id=card.deck_id,
        reviewers=card.reviewers,
        version=card.version,
        **asdict(card.content),
    )


@router.put(
    "/{card_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Conflict, Forbidden, NotFound),
)
def edit_card(context: CurrentContext, person: Visitor, card_id: UUID, change: CardChange) -> None:
    decks.edit_card(context, person, card_id, **change.model_dump(), now=now())


@router.delete(
    "/{card_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(Forbidden, NotFound)
)
def delete_card(context: CurrentContext, person: Visitor, card_id: UUID) -> None:
    decks.delete_card(context, person, card_id, now=now())
