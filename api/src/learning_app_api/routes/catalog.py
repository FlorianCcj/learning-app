from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.routes.texts import Name
from learning_app_api.services import catalog
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound, Refused

router = APIRouter()

_REFUSED = errors(AccountRequired, Forbidden, NotFound, Refused)


class NewPublication(BaseModel):
    """`public_tags`: free, the same whatever the spelling (D-111). `language`: optional."""

    public_tags: list[Name] = Field(default=[], max_length=50)
    language: str | None = Field(default=None, max_length=20)


class PublicationAnswer(BaseModel):
    """The public tags are shown to everyone once public; before, to who manages it (CA-105)."""

    model_config = ConfigDict(from_attributes=True)

    public: bool
    public_tags: list[str]
    language: str | None


class CatalogDeckAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    # Shown to all accounts: they were told before publishing (D-71).
    creator: str | None
    card_count: int
    public_tags: list[str]
    language: str | None
    published_at: datetime


class TagSuggestionAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    deck_count: int


@router.put(
    "/decks/{deck_id}/publication", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def publish_deck(
    context: CurrentContext, person: Visitor, deck_id: UUID, new: NewPublication
) -> None:
    """By who manages the deck: publishes it, or changes its public tags and language."""
    catalog.publish(
        context, person, deck_id, public_tags=new.public_tags, language=new.language, now=now()
    )


@router.delete(
    "/decks/{deck_id}/publication", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def make_deck_private(
    context: CurrentContext, person: Visitor, deck_id: UUID, later: bool = True
) -> None:
    """Later: those who added it keep it for a while (D-72)."""
    catalog.make_private(context, person, deck_id, later=later, now=now())


@router.get("/decks/{deck_id}/publication", responses=errors(NotFound))
def read_publication(context: CurrentContext, person: Visitor, deck_id: UUID) -> PublicationAnswer:
    return PublicationAnswer.model_validate(catalog.read_publication(context, person, deck_id))


@router.get("/catalog", responses=errors(AccountRequired))
def list_catalog(
    context: CurrentContext,
    person: Visitor,
    text: Annotated[str, Query(max_length=100)] = "",
    tags: Annotated[list[Name], Query(max_length=10)] = [],  # noqa: B006 - FastAPI copies it
    language: Annotated[str | None, Query(max_length=20)] = None,
) -> list[CatalogDeckAnswer]:
    """For accounts only (D-46). Personal tags never appear (D-69)."""
    found = catalog.list_catalog(context, person, text=text, tags=tags, language=language)
    return [CatalogDeckAnswer.model_validate(deck) for deck in found]


@router.get("/catalog/tags", responses=errors(AccountRequired))
def suggest_public_tags(
    context: CurrentContext, person: Visitor, text: Annotated[str, Query(max_length=100)] = ""
) -> list[TagSuggestionAnswer]:
    return [
        TagSuggestionAnswer.model_validate(tag)
        for tag in catalog.suggest_tags(context, person, text)
    ]
