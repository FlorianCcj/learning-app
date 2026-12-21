from datetime import datetime
from typing import Annotated, Self
from uuid import UUID

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.domain.cards.content import Kind as CardKind
from learning_app_api.domain.notifications.kinds import NotificationKind, NotificationType
from learning_app_api.routes.errors import errors
from learning_app_api.services import card_errors, notifications
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound
from learning_app_api.services.notifications import Opens

router = APIRouter()

PAGE = 50


class OpensAnswer(BaseModel):
    kind: Opens
    id: UUID


class NotificationAnswer(BaseModel):
    """A kind and its parameters: the site writes the sentence (D-86)."""

    id: UUID
    type: NotificationType
    kind: NotificationKind
    actor: str | None
    params: dict[str, str | int]
    # Null: nothing to open any more.
    target: OpensAnswer | None
    created_at: datetime
    read: bool

    @classmethod
    def of(cls, shown: notifications.Shown) -> Self:
        target = shown.target and OpensAnswer(kind=shown.target[0], id=shown.target[1])
        return cls(**vars(shown) | {"target": target})


class SettingAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    type: NotificationType
    enabled: bool
    imposed: bool


class SettingChange(BaseModel):
    enabled: bool


class NewCardError(BaseModel):
    message: str


class CardErrorAnswer(BaseModel):
    id: UUID
    card_id: UUID
    kind: CardKind
    front: str
    back: str
    message: str
    author: str | None
    closed: bool


class CardErrorOutcome(BaseModel):
    # False: nothing to correct.
    fixed: bool


@router.get("/notifications", responses=errors(AccountRequired))
def list_notifications(
    context: CurrentContext,
    person: Visitor,
    type: NotificationType | None = None,
    unread: bool = False,
    before: UUID | None = None,
    size: Annotated[int, Query(ge=1, le=PAGE)] = PAGE,
) -> list[NotificationAnswer]:
    """The newest first. `before`: the last one of the previous page."""
    found = notifications.list_notifications(
        context, person, type_=type, unread=unread, before=before, size=size
    )
    return [NotificationAnswer.of(shown) for shown in found]


@router.post(
    "/notifications/read",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired),
)
def mark_all_read(context: CurrentContext, person: Visitor) -> None:
    notifications.mark_read(context, person, now=now())


@router.post(
    "/notifications/{notification_id}/read",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired),
)
def mark_read(context: CurrentContext, person: Visitor, notification_id: UUID) -> None:
    notifications.mark_read(context, person, notification_id, now=now())


@router.get("/notifications/settings", responses=errors(AccountRequired))
def list_settings(context: CurrentContext, person: Visitor) -> list[SettingAnswer]:
    found = notifications.list_settings(context, person)
    return [SettingAnswer.model_validate(setting) for setting in found]


@router.put(
    "/notifications/settings/{type}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired),
)
def change_setting(
    context: CurrentContext, person: Visitor, type: NotificationType, change: SettingChange
) -> None:
    notifications.change_setting(context, person, type, change.enabled)


@router.post(
    "/cards/{card_id}/errors",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, Forbidden, NotFound),
)
def report_error(
    context: CurrentContext, person: Visitor, card_id: UUID, error: NewCardError
) -> None:
    """Sent to those who can correct the card, with my pseudonym."""
    card_errors.report_error(context, person, card_id, error.message, now=now())


@router.get("/card-errors/{error_id}", responses=errors(Forbidden, NotFound))
def read_error(context: CurrentContext, person: Visitor, error_id: UUID) -> CardErrorAnswer:
    found = card_errors.read_error(context, person, error_id)
    content = vars(found.content)
    return CardErrorAnswer(**content, **{k: v for k, v in vars(found).items() if k != "content"})


@router.post(
    "/card-errors/{error_id}/close",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(Forbidden, NotFound),
)
def close_error(
    context: CurrentContext, person: Visitor, error_id: UUID, outcome: CardErrorOutcome
) -> None:
    """The person who wrote it is told."""
    card_errors.close_error(context, person, error_id, fixed=outcome.fixed, now=now())
