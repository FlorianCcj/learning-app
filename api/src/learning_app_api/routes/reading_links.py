from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now, set_cookie
from learning_app_api.routes.errors import errors
from learning_app_api.services import reading_links
from learning_app_api.services.context import Forbidden, NotFound, Refused
from learning_app_api.services.sharing import TargetKind

router = APIRouter()


class LinkAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    expires_at: datetime
    max_uses: int | None
    use_count: int


class NewLink(BaseModel):
    """`max_uses`: null for as many browsers as want. The instance proposes values: see
    `/api/instance`."""

    max_uses: int | None
    days: int


class CreatedLinkAnswer(BaseModel):
    """`token`: shown this once only."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    token: str


class OpenLink(BaseModel):
    token: str = Field(max_length=200)


class OpenedLinkAnswer(BaseModel):
    kind: TargetKind
    id: UUID


_REFUSED = errors(Forbidden, NotFound, Refused)


@router.get("/accesses/{kind}/{target_id}/links", responses=_REFUSED)
def list_links(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID
) -> list[LinkAnswer]:
    """For those who manage the deck or the folder."""
    return [
        LinkAnswer.model_validate(link)
        for link in reading_links.list_links(context, person, kind, target_id, now=now())
    ]


@router.post("/accesses/{kind}/{target_id}/links", responses=_REFUSED)
def create_link(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID, new: NewLink
) -> CreatedLinkAnswer:
    created = reading_links.create_link(
        context, person, kind, target_id, max_uses=new.max_uses, days=new.days, now=now()
    )
    return CreatedLinkAnswer.model_validate(created)


@router.delete(
    "/reading-links/{link_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def revoke_link(context: CurrentContext, person: Visitor, link_id: UUID) -> None:
    """Who opened it loses the access it gave."""
    reading_links.revoke_link(context, person, link_id)


@router.post("/reading-links/open", responses=errors(NotFound, Refused))
def open_link(
    context: CurrentContext, person: Visitor, opened: OpenLink, response: Response
) -> OpenedLinkAnswer:
    """Without an account, this opens a session: the progress is kept there."""
    found = reading_links.open_link(context, person, opened.token, now=now())
    if found.new_session:
        set_cookie(response, found.new_session, context.settings)
    return OpenedLinkAnswer(kind=found.kind, id=found.id)
