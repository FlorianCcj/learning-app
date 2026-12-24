from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.decks import DeckAnswer
from learning_app_api.routes.errors import errors
from learning_app_api.routes.sharing import RightName
from learning_app_api.routes.texts import Name
from learning_app_api.services import folders, labels
from learning_app_api.services.context import Forbidden, NotFound

router = APIRouter()

# Each name is a line to write, for each card: one request must stay short (#50).
MAX_NAMES = 100
Names = Annotated[list[Name], Field(max_length=MAX_NAMES)]


class LabelNames(BaseModel):
    """These names and no others. The ones that do not exist yet are created."""

    names: Names


class LabelName(BaseModel):
    name: Name


class LabelAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class LabelSummaryAnswer(LabelAnswer):
    item_count: int


class FolderNameAnswer(LabelAnswer):
    """`creator`: a pseudonym; null for one of mine."""

    creator: str | None


class FolderAnswer(FolderNameAnswer):
    right: RightName
    item_count: int
    persons: int


class LabelledCardAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    can_manage: bool
    deck_name: str | None
    front: str


class LabelContentAnswer(LabelAnswer):
    creator: str | None
    right: RightName
    # A folder: others reach what it holds.
    shared: bool
    persons: int
    in_review: bool
    decks: list[DeckAnswer]
    cards: list[LabelledCardAnswer]
    # Pseudonyms, by identifier of the deck or card. Not for what its creator put there.
    added_by: dict[UUID, str]


class DeckLabelsAnswer(BaseModel):
    deck: list[LabelAnswer]
    # Names, by identifier of the card. A card without a label is not listed.
    cards: dict[UUID, list[str]]
    folders: list[FolderNameAnswer]


@router.get("/labels")
def list_labels(context: CurrentContext, person: Visitor) -> list[LabelSummaryAnswer]:
    found = labels.list_labels(context, person)
    return [LabelSummaryAnswer.model_validate(label) for label in found]


@router.get("/labels/{label_id}", responses=errors(NotFound))
def read_label(context: CurrentContext, person: Visitor, label_id: UUID) -> LabelContentAnswer:
    """A tag of mine, or a folder."""
    found = labels.read_label(context, person, label_id, now=now())
    return LabelContentAnswer(
        id=found.id,
        name=found.name,
        creator=found.creator,
        right=RightName.of(found.right),
        shared=found.shared,
        persons=found.persons,
        in_review=found.in_review,
        added_by=found.added_by,
        decks=[DeckAnswer.of(deck) for deck in found.decks],
        cards=[LabelledCardAnswer.model_validate(card) for card in found.cards],
    )


@router.get("/folders")
def list_folders(context: CurrentContext, person: Visitor) -> list[FolderAnswer]:
    """Those I share and those shared with me."""
    return [
        FolderAnswer(**vars(folder) | {"right": RightName.of(folder.right)})
        for folder in folders.list_folders(context, person)
    ]


_REFUSED = errors(Forbidden, NotFound)


@router.delete(
    "/labels/{label_id}/sharing", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def stop_sharing(context: CurrentContext, person: Visitor, label_id: UUID) -> None:
    """The folder becomes a tag again."""
    folders.stop_sharing(context, person, label_id, now=now())


@router.put("/labels/{label_id}/review", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def follow(context: CurrentContext, person: Visitor, label_id: UUID) -> None:
    """What it holds enters my reviews, now and later."""
    folders.follow(context, person, label_id, True, now=now())


@router.delete(
    "/labels/{label_id}/review", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def stop_following(context: CurrentContext, person: Visitor, label_id: UUID) -> None:
    folders.follow(context, person, label_id, False, now=now())


@router.put(
    "/labels/{label_id}/decks/{deck_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def put_deck_in(context: CurrentContext, person: Visitor, label_id: UUID, deck_id: UUID) -> None:
    """Shares the deck with everyone who reaches the folder."""
    folders.put_in(context, person, label_id, deck_id=deck_id, now=now())


@router.delete(
    "/labels/{label_id}/decks/{deck_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def take_deck_out(context: CurrentContext, person: Visitor, label_id: UUID, deck_id: UUID) -> None:
    folders.take_out(context, person, label_id, deck_id=deck_id)


@router.put(
    "/labels/{label_id}/cards/{card_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def put_card_in(context: CurrentContext, person: Visitor, label_id: UUID, card_id: UUID) -> None:
    folders.put_in(context, person, label_id, card_id=card_id, now=now())


@router.delete(
    "/labels/{label_id}/cards/{card_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def take_card_out(context: CurrentContext, person: Visitor, label_id: UUID, card_id: UUID) -> None:
    folders.take_out(context, person, label_id, card_id=card_id)


@router.put("/labels/{label_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def rename_label(
    context: CurrentContext, person: Visitor, label_id: UUID, label: LabelName
) -> None:
    labels.rename_label(context, person, label_id, label.name)


@router.delete("/labels/{label_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def delete_label(context: CurrentContext, person: Visitor, label_id: UUID) -> None:
    labels.delete_label(context, person, label_id, now=now())


@router.get("/decks/{deck_id}/labels", responses=errors(NotFound))
def deck_labels(context: CurrentContext, person: Visitor, deck_id: UUID) -> DeckLabelsAnswer:
    """Mine only: nobody sees the tags of others. And the folders I reach that hold this deck."""
    on_deck, on_cards, on_folders = labels.deck_labels(context, person, deck_id)
    return DeckLabelsAnswer(
        deck=[LabelAnswer.model_validate(label) for label in on_deck],
        cards=on_cards,
        folders=[FolderNameAnswer.model_validate(folder) for folder in on_folders],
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
