"""Counts the writes and the exports, and refuses for a while whoever sends too many (D-134)."""

from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from learning_app_api.auth.origin import READS
from learning_app_api.auth.session import now, read_cookie
from learning_app_api.config import Settings
from learning_app_api.services.context import TooManyRequests
from learning_app_api.services.limits import WINDOW, count_request

# Files made on request, which take far more time than a page (#51).
EXPORTS = ("/me/export", "/anki")


async def not_too_many(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Other reads are not counted: counting costs a write, which would cost more than the
    read."""
    context = request.app.state.context
    if request.method not in READS or request.url.path.endswith(EXPORTS):
        try:
            await run_in_threadpool(
                count_request,
                context,
                token=read_cookie(request),
                address=address_of(request, context.settings),
                now=now(),
            )
        except TooManyRequests as refusal:
            return JSONResponse(
                {"detail": refusal.code},
                status.HTTP_429_TOO_MANY_REQUESTS,
                {"Retry-After": str(int(WINDOW.total_seconds()))},
            )
    return await call_next(request)


# Whoever comes without a known address: all counted together, never let through (#32).
UNKNOWN = "unknown"


def address_of(request: Request, settings: Settings) -> str:
    """Never to be written down: only its fingerprint is counted (D-134)."""
    if settings.client_ip_header:
        return request.headers.get(settings.client_ip_header) or UNKNOWN
    return request.client.host if request.client else UNKNOWN
