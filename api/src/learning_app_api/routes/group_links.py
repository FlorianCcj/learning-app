from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import group_links
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound, Refused
from learning_app_api.services.group_links import Entry

router = APIRouter()

_REFUSED = errors(AccountRequired, Forbidden, NotFound, Refused)


class NewGroupLink(BaseModel):
    """At least one limit: a number of uses, a number of days, or both."""

    max_uses: int | None = None
    days: int | None = None
    needs_approval: bool = True


class GroupLinkAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    expires_at: datetime | None
    max_uses: int | None
    uses: int
    needs_approval: bool


class JoinRequestAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    pseudonym: str
    name: str | None
    asked_at: datetime


class GroupLinksAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    links: list[GroupLinkAnswer]
    requests: list[JoinRequestAnswer]


class Approval(BaseModel):
    needs_approval: bool


class Code(BaseModel):
    code: str = Field(max_length=40)


class JoinWith(Code):
    """`show_name`: never chosen in advance (D-96)."""

    show_name: bool | None = None
    share_progress: bool = True


class CodePreviewAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    group_id: UUID
    group_name: str
    needs_approval: bool
    entry: Entry | None
    tracked_by: list[str]


class JoinedAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    group_id: UUID
    entry: Entry


class RequestsAnswer(BaseModel):
    """One by one or all at once (D-112)."""

    ids: list[UUID] = Field(min_length=1, max_length=500)
    accept: bool


@router.post("/groups/{group_id}/links", status_code=status.HTTP_201_CREATED, responses=_REFUSED)
def create_group_link(
    context: CurrentContext, person: Visitor, group_id: UUID, new: NewGroupLink
) -> GroupLinkAnswer:
    """By those responsible. The code is shown again on the group's page, to show in class."""
    created = group_links.create_link(
        context,
        person,
        group_id,
        max_uses=new.max_uses,
        days=new.days,
        needs_approval=new.needs_approval,
        now=now(),
    )
    return GroupLinkAnswer.model_validate(created)


@router.get("/groups/{group_id}/links", responses=_REFUSED)
def list_group_links(context: CurrentContext, person: Visitor, group_id: UUID) -> GroupLinksAnswer:
    """The links that can still be used, and the requests to let in."""
    found = group_links.list_links(context, person, group_id, now=now())
    return GroupLinksAnswer.model_validate(found)


@router.put(
    "/group-links/{link_id}/approval",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def set_group_link_approval(
    context: CurrentContext, person: Visitor, link_id: UUID, approval: Approval
) -> None:
    group_links.set_approval(context, person, link_id, approval.needs_approval)


@router.delete("/group-links/{link_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def revoke_group_link(context: CurrentContext, person: Visitor, link_id: UUID) -> None:
    group_links.revoke_link(context, person, link_id)


@router.post("/group-links/look-up", responses=errors(AccountRequired, NotFound))
def look_up_group_code(context: CurrentContext, person: Visitor, code: Code) -> CodePreviewAnswer:
    """The name of the group, only for a code that can still be used (CA-81)."""
    return CodePreviewAnswer.model_validate(
        group_links.look_up(context, person, code.code, now=now())
    )


@router.post("/group-links/join", responses=errors(AccountRequired, NotFound, Refused))
def join_group(context: CurrentContext, person: Visitor, join: JoinWith) -> JoinedAnswer:
    joined = group_links.join(
        context,
        person,
        join.code,
        show_name=join.show_name,
        share_progress=join.share_progress,
        now=now(),
    )
    return JoinedAnswer.model_validate(joined)


@router.post("/join-requests/answer", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def answer_join_requests(context: CurrentContext, person: Visitor, answer: RequestsAnswer) -> None:
    """Declined, the place is given back (D-121)."""
    group_links.answer_requests(context, person, answer.ids, accept=answer.accept, now=now())
