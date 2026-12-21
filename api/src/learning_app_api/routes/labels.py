from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.decks import DeckAnswer
from learning_app_api.routes.errors import errors
from learning_app_api.services import labels
from learning_app_api.services.context import NotFound

router = APIRouter()


class LabelNames(BaseModel):
    """These names and no others. The ones that do not exist yet are created."""

    names: list[str]


class LabelName(BaseModel):
    name: str


class LabelAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class LabelSummaryAnswer(LabelAnswer):
    item_count: int


class LabelledCardAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    deck_name: str | None
    front: str


class LabelContentAnswer(LabelAnswer):
    decks: list[DeckAnswer]
    cards: list[LabelledCardAnswer]


class DeckLabelsAnswer(BaseModel):
    deck: list[LabelAnswer]
    # Names, by identifier of the card. A card without a label is not listed.
    cards: dict[UUID, list[str]]


@router.get("/labels")
def list_labels(context: CurrentContext, person: Visitor) -> list[LabelSummaryAnswer]:
    found = labels.list_labels(context, person)
    return [LabelSummaryAnswer.model_validate(label) for label in found]


@router.get("/labels/{label_id}", responses=errors(NotFound))
def read_label(context: CurrentContext, person: Visitor, label_id: UUID) -> LabelContentAnswer:
    found = labels.read_label(context, person, label_id)
    return LabelContentAnswer(
        id=found.id,
        name=found.name,
        decks=[DeckAnswer.of(deck) for deck in found.decks],
        cards=[LabelledCardAnswer.model_validate(card) for card in found.cards],
    )


@router.put(
    "/labels/{label_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound)
)
def rename_label(
    context: CurrentContext, person: Visitor, label_id: UUID, label: LabelName
) -> None:
    labels.rename_label(context, person, label_id, label.name)


@router.delete(
    "/labels/{label_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound)
)
def delete_label(context: CurrentContext, person: Visitor, label_id: UUID) -> None:
    labels.delete_label(context, person, label_id)


@router.get("/decks/{deck_id}/labels", responses=errors(NotFound))
def deck_labels(context: CurrentContext, person: Visitor, deck_id: UUID) -> DeckLabelsAnswer:
    """Mine only: nobody sees the labels of others."""
    on_deck, on_cards = labels.deck_labels(context, person, deck_id)
    return DeckLabelsAnswer(
        deck=[LabelAnswer.model_validate(label) for label in on_deck], cards=on_cards
    )


@router.put(
    "/decks/{deck_id}/labels", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound)
)
def label_deck(context: CurrentContext, person: Visitor, deck_id: UUID, new: LabelNames) -> None:
    labels.label_deck(context, person, deck_id, new.names, now=now())


@router.put(
    "/cards/{card_id}/labels", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound)
)
def label_card(context: CurrentContext, person: Visitor, card_id: UUID, new: LabelNames) -> None:
    labels.label_card(context, person, card_id, new.names, now=now())
