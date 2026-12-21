from datetime import UTC, datetime, timedelta

from fastapi import Request, Response

from learning_app_api.config import Settings

COOKIE = "session"
# The longest a browser accepts. The session itself ends earlier, after SESSION_DAYS without
# a visit: the API decides, the cookie only has to last longer.
COOKIE_LIFE = timedelta(days=400)


def read_cookie(request: Request) -> str | None:
    return request.cookies.get(COOKIE)


def set_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(COOKIE_LIFE.total_seconds()),
        httponly=True,
        secure=settings.public_url.scheme == "https",
        samesite="lax",
    )


def forget_cookie(response: Response) -> None:
    response.delete_cookie(COOKIE)


def now() -> datetime:
    return datetime.now(UTC)
