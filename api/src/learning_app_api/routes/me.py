from datetime import datetime
from typing import Literal

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, LeavingVisitor, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.routes.texts import Name
from learning_app_api.services import accounts
from learning_app_api.services.context import AccountRequired, Refused

router = APIRouter(prefix="/me")


class ProfileAnswer(BaseModel):
    """Of the person who asks, and of nobody else."""

    model_config = ConfigDict(from_attributes=True)

    pseudonym: str
    email: str
    first_name: str | None
    last_name: str | None
    unread_notifications: int
    # Opens the moderation of the catalog: the API refuses anyone else (D-14, D-161).
    admin: bool
    # Being deleted: everything else is refused until it is cancelled (D-80).
    erase_at: datetime | None
    # Without one, there is nothing to change: opened by the fake Google.
    has_password: bool


class GuestLimitsAnswer(BaseModel):
    """Without an account. `nearly_deleted`: they came back just before everything was."""

    model_config = ConfigDict(from_attributes=True)

    card_count: int
    card_limit: int
    inactivity_days: int
    nearly_deleted: bool


class MeAnswer(BaseModel):
    """`nobody`: this browser has not created anything yet."""

    kind: Literal["account", "guest", "nobody"]
    profile: ProfileAnswer | None = None
    guest: GuestLimitsAnswer | None = None


@router.get("")
def read_me(context: CurrentContext, person: LeavingVisitor) -> MeAnswer:
    found = accounts.read_profile(context, person, now=now())
    if isinstance(found, accounts.Profile):
        return MeAnswer(kind="account", profile=ProfileAnswer.model_validate(found))
    if found:
        return MeAnswer(kind="guest", guest=GuestLimitsAnswer.model_validate(found))
    return MeAnswer(kind="nobody")


class NewProfile(BaseModel):
    pseudonym: Name
    first_name: Name = ""
    last_name: Name = ""


@router.put(
    "/profile",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, Refused),
)
def change_profile(context: CurrentContext, person: Visitor, profile: NewProfile) -> None:
    accounts.change_profile(context, person, **profile.model_dump())
