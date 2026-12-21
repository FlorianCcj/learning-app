"""Who may call a route. Every route declares one of ACCESS_RULES; a test refuses the others."""

import hmac
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request, status

from learning_app_api.auth.session import now, read_cookie
from learning_app_api.services.accounts import ensure_test_account
from learning_app_api.services.context import Context
from learning_app_api.services.sessions import identify


def get_context(request: Request) -> Context:
    return request.app.state.context


CurrentContext = Annotated[Context, Depends(get_context)]


def anyone() -> None:
    """Open to all, without an account. Writing it down makes it a choice, not an oversight."""


def scheduler_only(
    context: CurrentContext, authorization: Annotated[str | None, Header()] = None
) -> None:
    """The daily run: Vercel sends CRON_SECRET in this header. Without a secret, nobody enters."""
    secret = context.settings.cron_secret
    expected = f"Bearer {secret.get_secret_value()}" if secret else None
    if expected is None or not hmac.compare_digest(
        (authorization or "").encode(), expected.encode()
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "scheduler_only")


def visitor(context: CurrentContext, request: Request) -> UUID | None:
    """Open to all; says who is asking, if their session is known. What they may do with an
    object is decided by the service."""
    if context.settings.auth_mode == "off":
        return ensure_test_account(context, now=now())
    return identify(context, read_cookie(request), now=now())


Visitor = Annotated[UUID | None, Depends(visitor)]

ACCESS_RULES = frozenset({anyone, scheduler_only, visitor})
