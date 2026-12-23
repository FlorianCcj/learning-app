from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.groups.invitees import Line
from learning_app_api.routes.errors import errors
from learning_app_api.routes.texts import Name
from learning_app_api.services import groups
from learning_app_api.services.context import (
    AccountRequired,
    Conflict,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.groups import InvitationState, Role

router = APIRouter()

_REFUSED = errors(AccountRequired, Forbidden, NotFound, Refused)


class NewGroup(BaseModel):
    """`invitees`: pseudonyms, one per line, or separated by commas. Addresses too, only if the
    instance says `share_by_address`: elsewhere they are skipped."""

    name: Name
    invitees: str = Field(default="", max_length=20_000)


class Invitees(BaseModel):
    invitees: str = Field(max_length=20_000)


class CreatedGroup(BaseModel):
    id: UUID


class InviteeAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    text: str
    line: Line


class InviteesPreviewAnswer(BaseModel):
    """Whether an address has an account is never told (D-62)."""

    model_config = ConfigDict(from_attributes=True)

    lines: list[InviteeAnswer]
    to_invite: int


class Invited(BaseModel):
    sent: int


class GroupSummaryAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    role: Role
    member_count: int


class MemberAnswer(BaseModel):
    """`name`: only when the member chose to show it to those responsible (D-96)."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    pseudonym: str
    name: str | None
    moderator: bool
    is_me: bool


class SentInvitationAnswer(BaseModel):
    """`to`: a pseudonym, or the address that the person who asks typed; null otherwise."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    to: str | None
    state: InvitationState
    expires_at: datetime


class GroupAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    role: Role
    owner: str
    member_count: int
    members: list[MemberAnswer]
    invitations: list[SentInvitationAnswer]
    show_name: bool | None
    invitation_id: UUID | None
    # Who sees the progress of members (CA-77).
    tracked_by: list[str]
    sharing_progress: bool | None


class ReceivedInvitationAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_id: UUID
    group_name: str
    invited_by: str | None
    expires_at: datetime
    tracked_by: list[str]


class Answer(BaseModel):
    """`show_name`: needed to accept; nothing is chosen in advance (D-96). `share_progress`:
    shared by default where someone teaches the group, stopped at will (D-115)."""

    accept: bool
    show_name: bool | None = None
    share_progress: bool = True


class Choice(BaseModel):
    value: bool


class Renamed(BaseModel):
    name: Name


@router.post(
    "/groups",
    status_code=status.HTTP_201_CREATED,
    responses=errors(AccountRequired, Conflict, Refused),
)
def create_group(context: CurrentContext, person: Visitor, new: NewGroup) -> CreatedGroup:
    """With the people to invite. No link is made (CA-82)."""
    return CreatedGroup(id=groups.create_group(context, person, new.name, new.invitees, now=now()))


@router.get("/groups")
def list_groups(context: CurrentContext, person: Visitor) -> list[GroupSummaryAnswer]:
    return [GroupSummaryAnswer.model_validate(g) for g in groups.list_groups(context, person)]


@router.post("/groups/invitees/preview", responses=errors(AccountRequired))
def preview_invitees(
    context: CurrentContext, person: Visitor, list_: Invitees
) -> InviteesPreviewAnswer:
    found = groups.preview_invitees(context, person, list_.invitees)
    return InviteesPreviewAnswer.model_validate(found)


@router.get("/group-invitations")
def my_invitations(context: CurrentContext, person: Visitor) -> list[ReceivedInvitationAnswer]:
    """Those still to answer, even with the notification turned off (CA-83)."""
    return [
        ReceivedInvitationAnswer.model_validate(invitation)
        for invitation in groups.my_invitations(context, person, now=now())
    ]


@router.post(
    "/group-invitations/{invitation_id}/answer",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def answer_invitation(
    context: CurrentContext, person: Visitor, invitation_id: UUID, answer: Answer
) -> None:
    groups.answer_invitation(
        context,
        person,
        invitation_id,
        accept=answer.accept,
        show_name=answer.show_name,
        share_progress=answer.share_progress,
        now=now(),
    )


@router.delete(
    "/group-invitations/{invitation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def cancel_invitation(context: CurrentContext, person: Visitor, invitation_id: UUID) -> None:
    groups.cancel_invitation(context, person, invitation_id)


@router.get("/groups/{group_id}", responses=errors(NotFound))
def read_group(context: CurrentContext, person: Visitor, group_id: UUID) -> GroupAnswer:
    """Members and invitations for those responsible only."""
    return GroupAnswer.model_validate(groups.read_group(context, person, group_id, now=now()))


@router.post("/groups/{group_id}/invitations", responses=_REFUSED)
def invite(context: CurrentContext, person: Visitor, group_id: UUID, list_: Invitees) -> Invited:
    return Invited(sent=groups.invite(context, person, group_id, list_.invitees, now=now()))


@router.put("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def rename_group(context: CurrentContext, person: Visitor, group_id: UUID, new: Renamed) -> None:
    groups.rename_group(context, person, group_id, new.name)


@router.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED)
def delete_group(context: CurrentContext, person: Visitor, group_id: UUID) -> None:
    groups.delete_group(context, person, group_id)


@router.delete(
    "/groups/{group_id}/membership", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def leave_group(context: CurrentContext, person: Visitor, group_id: UUID) -> None:
    groups.leave_group(context, person, group_id)


@router.put(
    "/groups/{group_id}/show-name", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def show_my_name(context: CurrentContext, person: Visitor, group_id: UUID, choice: Choice) -> None:
    groups.show_my_name(context, person, group_id, choice.value)


@router.put(
    "/memberships/{membership_id}/moderator",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=_REFUSED,
)
def set_moderator(
    context: CurrentContext, person: Visitor, membership_id: UUID, choice: Choice
) -> None:
    """The owner only."""
    groups.set_moderator(context, person, membership_id, choice.value)


@router.delete(
    "/memberships/{membership_id}", status_code=status.HTTP_204_NO_CONTENT, responses=_REFUSED
)
def remove_member(context: CurrentContext, person: Visitor, membership_id: UUID) -> None:
    groups.remove_member(context, person, membership_id)
