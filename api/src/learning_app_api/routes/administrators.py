"""Becoming an administrator with the install code (D-161)."""

from typing import Annotated

from fastapi import APIRouter, status
from pydantic import BaseModel, Field, SecretStr

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.config import INSTALL_CODE_MAX_CHARS
from learning_app_api.routes.errors import errors
from learning_app_api.routes.texts import Name
from learning_app_api.services import administrators
from learning_app_api.services.context import (
    AccountRequired,
    Conflict,
    Forbidden,
    TooManyRequests,
)

router = APIRouter(prefix="/me/administrator")


class NewAdministrator(BaseModel):
    """`pseudonym`: the one the page shows, in case the account has changed in another tab."""

    pseudonym: Name
    install_code: Annotated[SecretStr, Field(max_length=INSTALL_CODE_MAX_CHARS)]


@router.post(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, Conflict, Forbidden, TooManyRequests),
)
def become_admin(context: CurrentContext, person: Visitor, new: NewAdministrator) -> None:
    administrators.become_admin(
        context,
        person,
        pseudonym=new.pseudonym,
        code=new.install_code.get_secret_value(),
        now=now(),
    )
