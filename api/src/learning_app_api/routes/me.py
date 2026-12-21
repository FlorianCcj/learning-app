from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.services import accounts

router = APIRouter(prefix="/me")


class ProfileAnswer(BaseModel):
    """Of the person who asks, and of nobody else."""

    model_config = ConfigDict(from_attributes=True)

    pseudonym: str
    email: str
    first_name: str | None
    last_name: str | None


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
def read_me(context: CurrentContext, person: Visitor) -> MeAnswer:
    found = accounts.read_profile(context, person, now=now())
    if isinstance(found, accounts.Profile):
        return MeAnswer(kind="account", profile=ProfileAnswer.model_validate(found))
    if found:
        return MeAnswer(kind="guest", guest=GuestLimitsAnswer.model_validate(found))
    return MeAnswer(kind="nobody")
