from dataclasses import asdict
from typing import Self
from uuid import UUID

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now, set_cookie
from learning_app_api.domain.cards.content import Kind
from learning_app_api.routes.errors import errors
from learning_app_api.routes.sharing import RightName
from learning_app_api.routes.texts import Name
from learning_app_api.services import copies, decks, trash
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound

router = APIRouter(prefix="/decks")


class NewDeck(BaseModel):
    name: Name


class DeckAnswer(BaseModel):
    id: UUID
    name: str
    card_count: int
    # Mine on this deck.
    right: RightName
    # The pseudonym of who created it. Null: me.
    creator: str | None
    in_review: bool
    shared: bool
    # The name of the deck it was copied from.
    copied_from: str | None
    # Deleted: it can be read and copied until then.
    erased_in_days: int | None
    # In my trash only: my cards, from a deck that someone else deleted.
    kept: bool

    @classmethod
    def of(cls, deck: decks.DeckSummary) -> Self:
        return cls(**vars(deck) | {"right": RightName.of(deck.right)})


class NewCard(BaseModel):
    kind: Kind = Kind.ONE_WAY
    front: str
    back: str


class CardAnswer(BaseModel):
    id: UUID
    kind: Kind
    front: str
    back: str
    can_edit: bool
    can_delete: bool
    suspended: bool
    started: bool
    due: bool
    version: int
    can_manage: bool
    copied_from: str | None
    suspended_for_all: bool
    suspended_by: str | None

    @classmethod
    def of(cls, card: decks.CardContent) -> Self:
        return cls(
            **asdict(card.content), **{k: v for k, v in vars(card).items() if k != "content"}
        )


@router.get("")
def list_decks(context: CurrentContext, person: Visitor) -> list[DeckAnswer]:
    return [DeckAnswer.of(deck) for deck in decks.list_decks(context, person)]


@router.post("", status_code=status.HTTP_201_CREATED, responses=errors(AccountRequired))
def create_deck(
    context: CurrentContext, person: Visitor, new: NewDeck, response: Response
) -> DeckAnswer:
    created = decks.create_deck(context, person, new.name, now=now())
    if created.new_session:
        set_cookie(response, created.new_session, context.settings)
    return DeckAnswer.of(created.deck)


@router.get("/trash")
def list_trash(context: CurrentContext, person: Visitor) -> list[DeckAnswer]:
    """The first to be erased first."""
    return [DeckAnswer.of(deck) for deck in trash.list_trash(context, person)]


@router.get("/{deck_id}", responses=errors(NotFound))
def read_deck(context: CurrentContext, person: Visitor, deck_id: UUID) -> DeckAnswer:
    return DeckAnswer.of(decks.read_deck(context, person, deck_id, now=now()))


@router.delete(
    "/{deck_id}", status_code=status.HTTP_204_NO_CONTENT, responses=errors(Forbidden, NotFound)
)
def delete_deck(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    """Now. Whoever added or changed cards finds those in their trash."""
    trash.delete_now(context, person, deck_id, now=now())


class ConsequencesAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    card_count: int
    persons: int
    # By pseudonym.
    contributors: dict[str, int]
    days: int


@router.get("/{deck_id}/deletion", responses=errors(Forbidden, NotFound))
def read_consequences(
    context: CurrentContext, person: Visitor, deck_id: UUID
) -> ConsequencesAnswer:
    """What deleting this deck would take away, and from how many people."""
    return ConsequencesAnswer.model_validate(trash.consequences(context, person, deck_id))


@router.put(
    "/{deck_id}/deletion",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def delete_deck_later(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    """The others have some days left to copy it."""
    trash.delete_later(context, person, deck_id, now=now())


@router.delete(
    "/{deck_id}/deletion",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def cancel_deletion(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    trash.cancel(context, person, deck_id, now=now())


@router.put("/{deck_id}/review", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound))
def add_to_review(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    decks.choose_for_review(context, person, deck_id, True, now=now())


@router.delete(
    "/{deck_id}/review", status_code=status.HTTP_204_NO_CONTENT, responses=errors(NotFound)
)
def remove_from_review(context: CurrentContext, person: Visitor, deck_id: UUID) -> None:
    decks.choose_for_review(context, person, deck_id, False, now=now())


@router.get("/{deck_id}/cards", responses=errors(NotFound))
def list_cards(context: CurrentContext, person: Visitor, deck_id: UUID) -> list[CardAnswer]:
    return [CardAnswer.of(card) for card in decks.list_cards(context, person, deck_id)]


@router.post(
    "/{deck_id}/cards",
    status_code=status.HTTP_201_CREATED,
    responses=errors(Forbidden, NotFound),
)
def add_card(context: CurrentContext, person: Visitor, deck_id: UUID, new: NewCard) -> CardAnswer:
    card = decks.add_card(context, person, deck_id, **new.model_dump(), now=now())
    return CardAnswer.of(card)


class CopiedDeck(BaseModel):
    id: UUID


@router.post(
    "/{deck_id}/copy",
    status_code=status.HTTP_201_CREATED,
    responses=errors(AccountRequired, NotFound),
)
def copy_deck(context: CurrentContext, person: Visitor, deck_id: UUID) -> CopiedDeck:
    """A deck of my own, with the same cards. It does not follow the original."""
    return CopiedDeck(id=copies.copy_deck(context, person, deck_id, now=now()))
