from dataclasses import asdict
from typing import Self
from uuid import UUID

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now, set_cookie
from learning_app_api.domain.cards.content import Kind
from learning_app_api.routes.errors import errors
from learning_app_api.services import decks
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound

router = APIRouter(prefix="/decks")


class NewDeck(BaseModel):
    name: str


class DeckAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    card_count: int


class NewCard(BaseModel):
    kind: Kind = Kind.ONE_WAY
    front: str
    back: str


class CardAnswer(BaseModel):
    id: UUID
    kind: Kind
    front: str
    back: str
    suspended: bool
    started: bool

    @classmethod
    def of(cls, card: decks.CardContent) -> Self:
        return cls(
            id=card.id,
            **asdict(card.content),
            suspended=card.suspended,
            started=card.started,
        )


@router.get("")
def list_decks(context: CurrentContext, person: Visitor) -> list[DeckAnswer]:
    return [DeckAnswer.model_validate(deck) for deck in decks.list_decks(context, person)]


@router.post("", status_code=status.HTTP_201_CREATED, responses=errors(AccountRequired))
def create_deck(
    context: CurrentContext, person: Visitor, new: NewDeck, response: Response
) -> DeckAnswer:
    created = decks.create_deck(context, person, new.name, now=now())
    if created.new_session:
        set_cookie(response, created.new_session, context.settings)
    return DeckAnswer.model_validate(created.deck)


@router.get("/{deck_id}", responses=errors(NotFound))
def read_deck(context: CurrentContext, person: Visitor, deck_id: UUID) -> DeckAnswer:
    return DeckAnswer.model_validate(decks.read_deck(context, person, deck_id))


@router.delete(
    "/{deck_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(Forbidden, NotFound)
)
def delete_deck(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    decks.delete_deck(context, person, deck_id)


@router.get("/{deck_id}/cards", responses=errors(NotFound))
def list_cards(context: CurrentContext, person: Visitor, deck_id: UUID) -> list[CardAnswer]:
    return [CardAnswer.of(card) for card in decks.list_cards(context, person, deck_id)]


@router.post("/{deck_id}/cards", status_code=status.HTTP_201_CREATED, responses=errors(NotFound))
def add_card(context: CurrentContext, person: Visitor, deck_id: UUID, new: NewCard) -> CardAnswer:
    card = decks.add_card(context, person, deck_id, **new.model_dump(), now=now())
    return CardAnswer.of(card)
