"""The API's own security headers (#29). Behind the site, its proxy sets them too; on Vercel,
`vercel.json` sends `/api` straight here, and nothing else would.
"""

from collections.abc import Awaitable, Callable

from fastapi import Request, Response

HEADERS = {
    # The API sends data, never a page: nothing in an answer may run or be framed.
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    # A reading or invitation link is a secret: its address never goes to another site.
    "Referrer-Policy": "same-origin",
}
# Two years, as advised for a site that is only served over https; a browser ignores it over
# http. Kept here: an instance in production has no reason to change it.
HSTS = "max-age=63072000; includeSubDomains"
# In development, the documentation page loads its scripts from another site.
DOCS = "/api/docs"


async def security_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    for name, value in HEADERS.items():
        if name != "Content-Security-Policy" or not request.url.path.startswith(DOCS):
            response.headers.setdefault(name, value)
    if request.app.state.context.settings.app_env == "production":
        response.headers.setdefault("Strict-Transport-Security", HSTS)
    return response
