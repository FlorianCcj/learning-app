from datetime import datetime
from enum import StrEnum
from typing import Self
from uuid import UUID

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.access.right import Origin, Right
from learning_app_api.domain.accounts import EMAIL_MAX_CHARS
from learning_app_api.routes.errors import errors
from learning_app_api.services import sharing
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound, Refused
from learning_app_api.services.sharing import TargetKind

router = APIRouter()


class RightName(StrEnum):
    READ = "read"
    EDIT = "edit"
    MANAGE = "manage"
    OWN = "own"
    CREATE = "create"

    @classmethod
    def of(cls, right: Right) -> Self:
        return cls(right.name.lower())

    @property
    def right(self) -> Right:
        return Right[self.name]


class AccessAnswer(BaseModel):
    """`name`: a pseudonym, or the address that the person who asks typed themselves; null for an
    invitation sent by someone else."""

    id: UUID | None
    name: str | None
    right: RightName
    origin: Origin
    via: str | None
    is_me: bool
    given_by_me: bool
    removable: bool
    expires_at: datetime | None
    # Instead of a person, the members of this group.
    group: str | None
    # The folder that gives this access, from which the object can be taken out.
    folder_id: UUID | None


class AccessesAnswer(BaseModel):
    entries: list[AccessAnswer]
    giveable: list[RightName]


class NewAccess(BaseModel):
    """`to`: an exact pseudonym. An exact address too, only if the instance says
    `share_by_address`."""

    to: str = Field(max_length=EMAIL_MAX_CHARS)
    right: RightName


class NewGroupAccess(BaseModel):
    group_id: UUID
    right: RightName


class RightLeft(BaseModel):
    right: RightName | None
    origin: Origin | None = None
    via: str | None = None


@router.get("/accesses/{kind}/{target_id}", responses=errors(Forbidden, NotFound))
def list_accesses(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID
) -> AccessesAnswer:
    found = sharing.list_accesses(context, person, kind, target_id)
    return AccessesAnswer(
        entries=[
            AccessAnswer(**vars(entry) | {"right": RightName.of(entry.right)})
            for entry in found.entries
        ],
        giveable=[RightName.of(right) for right in found.giveable],
    )


@router.post(
    "/accesses/{kind}/{target_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, Forbidden, NotFound, Refused),
)
def share(
    context: CurrentContext, person: Visitor, kind: TargetKind, target_id: UUID, new: NewAccess
) -> None:
    sharing.share(context, person, kind, target_id, new.to, new.right.right, now=now())


@router.post(
    "/accesses/{kind}/{target_id}/groups",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, Forbidden, NotFound, Refused),
)
def share_with_group(
    context: CurrentContext,
    person: Visitor,
    kind: TargetKind,
    target_id: UUID,
    new: NewGroupAccess,
) -> None:
    """To those responsible for the group only: its members receive the right (D-68)."""
    sharing.share_with_group(
        context, person, kind, target_id, new.group_id, new.right.right, now=now()
    )


@router.get("/grants/{access_id}/right-left", responses=errors(Forbidden, NotFound))
def right_left(context: CurrentContext, person: Visitor, access_id: UUID) -> RightLeft:
    """What the person would keep if this access was taken back."""
    left = sharing.right_left(context, person, access_id)
    if left is None:
        return RightLeft(right=None)
    right, origin, via = left
    return RightLeft(right=RightName.of(right), origin=origin, via=via)


@router.delete(
    "/grants/{access_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def revoke(context: CurrentContext, person: Visitor, access_id: UUID) -> None:
    sharing.revoke(context, person, access_id, now=now())


@router.get("/known-persons")
def known_persons(context: CurrentContext, person: Visitor) -> list[str]:
    """Pseudonyms of the persons to whom I already gave something."""
    return sharing.known_persons(context, person)
