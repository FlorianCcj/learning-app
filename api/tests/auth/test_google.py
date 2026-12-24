"""Sign-in with Google, against a fake one that checks what it receives."""

import time
from base64 import urlsafe_b64encode
from hashlib import sha256
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from joserfc import jwt
from joserfc.jwk import KeySet, RSAKey

from learning_app_api.auth import google

KEY = RSAKey.generate_key(2048, {"kid": "k", "use": "sig"}, private=True)
OTHER_KEY = RSAKey.generate_key(2048, {"kid": "k", "use": "sig"}, private=True)
SETTINGS = {"auth_mode": "google", "google_client_id": "app", "google_client_secret": "s3cret"}


class FakeGoogle:
    def __init__(self) -> None:
        self.claims: dict[str, object] = {}
        self.key = KEY
        self.asked: dict[str, str] = {}
        self.down = False

    def follow(self, location: str) -> dict[str, str]:
        """What Google receives from the browser, and the state it sends back."""
        address = urlsplit(location)
        assert f"{address.scheme}://{address.netloc}{address.path}" == google.AUTHORIZE_URL
        self.asked = {name: values[0] for name, values in parse_qs(address.query).items()}
        return {"state": self.asked["state"], "code": "a-code"}

    def answer(self, request: httpx.Request) -> httpx.Response:
        if self.down:
            raise httpx.ConnectError("down")
        if str(request.url) == google.KEYS_URL:
            return httpx.Response(200, json=KeySet([KEY]).as_dict(private=False))
        sent = {name: values[0] for name, values in parse_qs(request.content.decode()).items()}
        challenge = urlsafe_b64encode(sha256(sent["code_verifier"].encode()).digest())
        assert challenge.rstrip(b"=").decode() == self.asked["code_challenge"]
        assert (sent["code"], sent["client_secret"]) == ("a-code", "s3cret")
        claims = {
            "iss": "https://accounts.google.com",
            "aud": "app",
            "sub": "42",
            "email": "Nina@example.com",
            "email_verified": True,
            "nonce": self.asked["nonce"],
            "exp": int(time.time()) + 600,
        } | self.claims
        return httpx.Response(
            200, json={"id_token": jwt.encode({"alg": "RS256", "kid": "k"}, claims, self.key)}
        )


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> FakeGoogle:
    fake = FakeGoogle()
    client = lambda: httpx.Client(transport=httpx.MockTransport(fake.answer))  # noqa: E731
    monkeypatch.setattr(google, "open_client", client)
    return fake


def start(client, fake: FakeGoogle, destination: str = "/decks") -> dict[str, str]:
    answer = client.get(f"/api/auth/start?next={destination}", follow_redirects=False)
    assert answer.status_code == 303
    return fake.follow(answer.headers["location"])


def come_back(client, query: dict[str, str]) -> str:
    answer = client.get("/api/auth/callback", params=query, follow_redirects=False)
    assert answer.status_code == 303
    return answer.headers["location"]


def test_first_time_then_again(make_client, fake: FakeGoogle) -> None:
    client = make_client(**SETTINGS)
    back = start(client, fake, "/exams/new")
    assert fake.asked["scope"] == "openid email"
    assert fake.asked["redirect_uri"] == "http://localhost:3000/api/auth/callback"
    assert come_back(client, back) == "/sign-in/welcome"
    assert client.get("/api/me").json()["kind"] == "nobody"
    assert client.get("/api/auth/pending").json()["email"] == "nina@example.com"
    account = {"age_declared": True, "pseudonym": "nina"}
    created = client.post("/api/auth/account", json=account)
    assert (created.status_code, created.json()) == (201, {"destination": "/exams/new"})
    assert client.get("/api/me").json()["profile"]["pseudonym"] == "nina"

    token = client.cookies["session"]
    assert client.post("/api/auth/sign-out").status_code == 204
    assert "session" not in client.cookies
    assert (
        make_client().get("/api/me", headers={"cookie": f"session={token}"}).json()["kind"]
        == "nobody"
    )
    assert come_back(client, start(client, fake, "/me")) == "/me"
    assert client.get("/api/me").json()["kind"] == "account"


@pytest.mark.parametrize(
    ("claims", "code"),
    [
        ({"email_verified": False}, "email_not_verified"),
        ({"email": None}, "email_not_verified"),
        ({"aud": "another-app"}, "sign_in_failed"),
        ({"iss": "https://evil.example"}, "sign_in_failed"),
        ({"nonce": "replayed"}, "sign_in_failed"),
        ({"exp": 1}, "sign_in_failed"),
    ],
)
def test_an_answer_that_cannot_be_trusted(make_client, fake: FakeGoogle, claims, code) -> None:
    client = make_client(**SETTINGS)
    fake.claims = claims

    assert come_back(client, start(client, fake)) == f"/sign-in?error={code}"
    assert client.get("/api/auth/pending").status_code == 404


def test_a_signature_from_someone_else(make_client, fake: FakeGoogle) -> None:
    client = make_client(**SETTINGS)
    fake.key = OTHER_KEY
    assert come_back(client, start(client, fake)) == "/sign-in?error=sign_in_failed"


def test_google_does_not_answer(make_client, fake: FakeGoogle) -> None:
    client = make_client(**SETTINGS)
    back = start(client, fake)
    fake.down = True
    assert come_back(client, back) == "/sign-in?error=sign_in_failed"


def test_the_answer_must_come_back_to_the_browser_that_asked(make_client, fake: FakeGoogle) -> None:
    """Otherwise a link could sign a victim in to the account of the attacker."""
    client = make_client(**SETTINGS)
    back = start(client, fake)

    assert come_back(make_client(**SETTINGS), back) == "/sign-in?error=sign_in_expired"
    assert come_back(client, back | {"state": "x"}) == "/sign-in?error=sign_in_failed"


@pytest.mark.parametrize(
    "next_", ["https://evil.example", "//evil.example", "/\\evil.example", "/a%0Ab"]
)
def test_signing_in_never_leads_to_another_site(client, next_: str) -> None:
    client.get(f"/api/auth/start?next={next_}", follow_redirects=False)
    client.post("/api/auth/mock", json={"email": "a@example.com"})
    account = {"age_declared": True, "pseudonym": "nina"}

    assert client.post("/api/auth/account", json=account).json() == {"destination": "/decks"}
