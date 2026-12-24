"""What the browser keeps while someone signs in: an encrypted cookie, for a few minutes.
Nothing is written in the database until the account is created (D-89)."""

import json
from base64 import urlsafe_b64encode
from dataclasses import asdict, dataclass

from cryptography.fernet import Fernet, InvalidToken
from fastapi import Request, Response

from learning_app_api.auth import google
from learning_app_api.domain.accounts import Identity
from learning_app_api.services.context import Context

COOKIE = "sign_in"
LIFE_SECONDS = 15 * 60
HOME = "/decks"


@dataclass(frozen=True)
class SigningIn:
    # Where the person wanted to go.
    destination: str
    # Until Google answers, then who it is.
    request: google.Request | None = None
    identity: Identity | None = None


def safe_destination(path: str | None) -> str:
    """A page of this site. `//` and `/\\` would lead to another one."""
    if not path or not path.startswith("/") or path[1:2] in ("/", "\\") or not path.isprintable():
        return HOME
    return path


def remember(response: Response, context: Context, signing_in: SigningIn) -> None:
    response.set_cookie(
        COOKIE,
        _cipher(context).encrypt(json.dumps(asdict(signing_in)).encode()).decode(),
        max_age=LIFE_SECONDS,
        httponly=True,
        secure=context.settings.public_url.scheme == "https",
        samesite="lax",
    )


def forget(response: Response) -> None:
    response.delete_cookie(COOKIE)


def recall(request: Request, context: Context) -> SigningIn | None:
    try:
        saved = json.loads(
            _cipher(context).decrypt(request.cookies.get(COOKIE, ""), ttl=LIFE_SECONDS)
        )
    except InvalidToken:
        return None
    return SigningIn(
        saved["destination"],
        google.Request(**saved["request"]) if saved["request"] else None,
        Identity(**saved["identity"]) if saved["identity"] else None,
    )


def _cipher(context: Context) -> Fernet:
    return Fernet(urlsafe_b64encode(context.key_for("sign in")))
