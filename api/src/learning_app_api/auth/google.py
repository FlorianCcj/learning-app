"""Asks Google who someone is: OpenID Connect, with PKCE, and their address only (D-63)."""

from base64 import urlsafe_b64encode
from dataclasses import dataclass
from hashlib import sha256
from secrets import compare_digest, token_urlsafe
from urllib.parse import urlencode

import httpx
from joserfc import jwt
from joserfc.errors import JoseError
from joserfc.jwk import KeySet

from learning_app_api.config import Settings
from learning_app_api.domain.accounts import Identity, clean_email

AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"  # noqa: S105 - an address
KEYS_URL = "https://www.googleapis.com/oauth2/v3/certs"
ISSUERS = ["https://accounts.google.com", "accounts.google.com"]
SCOPES = "openid email"
CALLBACK_PATH = "/api/auth/callback"
TIMEOUT_SECONDS = 10


class SignInFailed(Exception):
    """The code is for the site, which translates it."""

    def __init__(self, code: str = "sign_in_failed") -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Request:
    """What ties the answer of Google to the browser that asked."""

    state: str
    nonce: str
    verifier: str


def same(received: str, expected: str) -> bool:
    return compare_digest(received.encode(), expected.encode())


def new_request() -> Request:
    return Request(token_urlsafe(32), token_urlsafe(32), token_urlsafe(64))


def open_client() -> httpx.Client:
    return httpx.Client(timeout=TIMEOUT_SECONDS)


def authorize_url(settings: Settings, request: Request) -> str:
    digest = sha256(request.verifier.encode()).digest()
    query = {
        "client_id": settings.google_client_id,
        "redirect_uri": _callback(settings),
        "response_type": "code",
        "scope": SCOPES,
        "state": request.state,
        "nonce": request.nonce,
        "code_challenge": urlsafe_b64encode(digest).rstrip(b"=").decode(),
        "code_challenge_method": "S256",
        # Several accounts in one browser is common at school or in a family.
        "prompt": "select_account",
    }
    return f"{AUTHORIZE_URL}?{urlencode(query)}"


def fetch_identity(settings: Settings, request: Request, code: str) -> Identity:
    secret = settings.google_client_secret
    try:
        with open_client() as client:
            answer = client.post(
                TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": _callback(settings),
                    "client_id": settings.google_client_id,
                    "client_secret": secret.get_secret_value() if secret else "",
                    "code_verifier": request.verifier,
                },
            ).raise_for_status()
            keys = KeySet.import_key_set(client.get(KEYS_URL).raise_for_status().json())
        token = jwt.decode(answer.json()["id_token"], keys, algorithms=["RS256"])
        jwt.JWTClaimsRegistry(
            leeway=60,
            iss={"essential": True, "values": ISSUERS},
            aud={"essential": True, "value": settings.google_client_id},
            exp={"essential": True},
            nonce={"essential": True, "value": request.nonce},
            sub={"essential": True},
        ).validate(token.claims)
    except (httpx.HTTPError, JoseError, ValueError, KeyError) as error:
        raise SignInFailed from error
    # Otherwise anyone could pass for the owner of an address, and get what is shared with it.
    if token.claims.get("email_verified") is not True or not token.claims.get("email"):
        raise SignInFailed("email_not_verified")
    return Identity(str(token.claims["sub"]), clean_email(token.claims["email"]))


def _callback(settings: Settings) -> str:
    return str(settings.public_url).rstrip("/") + CALLBACK_PATH
