"""Refuses a write sent by a page of another site (TAD, section 7).

The browser joins the session cookie to every request to this address, whoever wrote the page.
It also says which site the page is from, and a page cannot lie about it.
"""

from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import HttpUrl

READS = {"GET", "HEAD", "OPTIONS"}
DEFAULT_PORTS = {"http": 80, "https": 443}


def origin_of(address: HttpUrl) -> str:
    """An address, written as browsers write it in the `Origin` header."""
    port = "" if address.port in (None, DEFAULT_PORTS[address.scheme]) else f":{address.port}"
    return f"{address.scheme}://{address.host}{port}"


async def same_origin_only(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Covers every route, those to come included."""
    allowed = origin_of(request.app.state.context.settings.public_url)
    if request.method not in READS and request.headers.get("origin") != allowed:
        return JSONResponse({"detail": "wrong_origin"}, status.HTTP_403_FORBIDDEN)
    return await call_next(request)
