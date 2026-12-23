"""s46: what the acceptance tests of `test_password_routes.py`, which are frozen, do not cover."""

import json

import pytest
from tests.routes.test_password_routes import NINA, PASSWORD
from tests.whole_database import places_of

from learning_app_api.store.engine import Database

CHANGE = {"current_password": PASSWORD, "new_password": "nuages-gris-du-matin"}
SIGN_IN = {"identifier": "nina_bio", "password": PASSWORD}
RECOVERY = {
    "identifier": "nina_bio",
    "recovery_code": "ABCD-EFGH-JKMN-PQRS",
    "new_password": "nuages-gris-du-matin",
}
TYPED_AGAIN = {"current_password": PASSWORD}


def test_an_address_that_signs_in_too_much_waits(make_client, database_url: str) -> None:
    """Sign-ins and sign-ups together, whoever they are about."""
    client = make_client(sign_in_rate_limit_address=2, client_ip_header="x-real-ip")

    def ask(path: str, address: str, body: dict[str, object]) -> tuple[int, str | None]:
        client.cookies.clear()
        answer = client.post(f"/api/auth/{path}", json=body, headers={"x-real-ip": address})
        return answer.status_code, answer.json().get("detail")

    assert ask("sign-up", "203.0.113.7", NINA)[0] == 201
    assert ask("sign-in", "203.0.113.7", SIGN_IN)[0] == 200
    refused = (429, "too_many_requests")
    assert ask("sign-in", "203.0.113.7", SIGN_IN | {"identifier": "sam"}) == refused
    assert ask("sign-up", "203.0.113.7", NINA) == refused
    assert ask("sign-in", "203.0.113.8", SIGN_IN)[0] == 200
    assert places_of(Database(database_url), "203.0.113") == set()


@pytest.mark.parametrize(
    "mode",
    [
        {"auth_mode": "off"},
        {"auth_mode": "google", "google_client_id": "a", "google_client_secret": "b"},
    ],
)
def test_a_password_only_opens_the_instances_that_offer_it(make_client, mode) -> None:
    client = make_client(**mode)
    asked = (
        ("POST", "sign-up", NINA),
        ("POST", "sign-in", SIGN_IN),
        ("PUT", "password", CHANGE),
        ("POST", "recovery", RECOVERY),
        ("POST", "recovery-codes", TYPED_AGAIN),
        ("PUT", "recovery-codes", TYPED_AGAIN),
    )
    for method, path, body in asked:
        answer = client.request(method, f"/api/auth/{path}", json=body)
        assert (answer.status_code, answer.json()) == (404, {"detail": "not_found"})
    assert client.get("/api/instance").json()["password_sign_in"] is False


def test_the_page_to_find_again_is_on_this_site(make_client) -> None:
    client = make_client()

    def sent_to(path: str, body: dict[str, object], destination: str) -> str:
        client.cookies.clear()
        answer = client.post(f"/api/auth/{path}", json=body | {"destination": destination})
        return answer.json()["destination"]

    assert sent_to("sign-up", NINA, "https://example.org/") == "/decks"
    for elsewhere in ("https://example.org/", "//example.org", "/\\example.org", "decks"):
        assert sent_to("sign-in", SIGN_IN, elsewhere) == "/decks"
    assert sent_to("sign-in", SIGN_IN, "/join?code=ABCD") == "/join?code=ABCD"


def test_every_text_sent_at_the_door_has_a_greatest_size(make_client) -> None:
    """Refused by the model, before anything reads it: the same for an account that exists."""
    client = make_client()
    assert client.post("/api/auth/sign-up", json=NINA).status_code == 201

    def ask(path: str, body: dict[str, object]) -> tuple[int, dict[str, object]]:
        # json.dumps writes half a character as an escape, as a program could.
        answer = client.post(
            f"/api/auth/{path}",
            content=json.dumps(body),
            headers={"content-type": "application/json"},
        )
        return answer.status_code, answer.json()

    refused = (422, {"detail": "invalid_request"})
    other = NINA | {"pseudonym": "sam", "email": "sam@example.com"}
    too_long = {"pseudonym": 201, "email": 255, "password": 1025, "destination": 2001}
    for field, size in too_long.items():
        assert ask("sign-up", other | {field: "a" * size}) == refused, field
    too_long = {"identifier": 255, "password": 1025, "destination": 2001}
    for field, size in too_long.items():
        assert ask("sign-in", SIGN_IN | {field: "a" * size}) == refused, field
    for identifier in ("nina_bio", "personne"):
        typed = {"identifier": identifier, "password": "a" * 1025}
        assert ask("sign-in", typed) == refused, identifier
    # Half a character.
    assert ask("sign-up", other | {"email": "sam\ud800@example.com"}) == refused
    for identifier in ("nina\ud800", "nina\ud800@example.com"):
        assert ask("sign-in", SIGN_IN | {"identifier": identifier}) == refused

    # Up to there, each rule keeps its own answer. Two accents on a letter, typed apart.
    letter = "e\u0302\u0301"
    told = (422, {"detail": "password_too_long", "limit": 128})
    assert ask("sign-up", other | {"password": letter * 129}) == told
    told = (422, {"detail": "pseudonym_invalid", "limit": 30})
    assert ask("sign-up", other | {"pseudonym": "a" * 31}) == told
    assert ask("sign-up", other | {"password": letter * 128})[0] == 201


def test_a_refusal_says_how_long_to_wait(make_client) -> None:
    """In seconds, for the programs that ask (RFC 9110). The same for an account that exists."""
    client = make_client(sign_in_attempts=1, sign_in_wait_minutes=2)
    assert client.post("/api/auth/sign-up", json=NINA).status_code == 201

    def wait(client, identifier: str) -> tuple[str, str | None]:
        body = {"identifier": identifier, "password": "trois-vaches-bleues-17"}
        for _ in range(2):
            answer = client.post("/api/auth/sign-in", json=body)
        assert answer.status_code == 429
        return answer.json()["detail"], answer.headers.get("retry-after")

    for identifier in ("nina_bio", "personne"):
        code, seconds = wait(client, identifier)
        assert code == "sign_in_blocked"
        # Two minutes, less the time that this test takes.
        assert seconds and 100 < int(seconds) <= 120

    # Someone signed in, who types their password again.
    typed = CHANGE | {"current_password": "trois-vaches-bleues-17"}
    told = [client.put("/api/auth/password", json=typed) for _ in range(2)]
    codes = [(answer.status_code, answer.json()["detail"]) for answer in told]
    assert codes == [(422, "current_password_wrong"), (429, "current_password_blocked")]
    assert 100 < int(told[1].headers["retry-after"]) <= 120

    busy = make_client(sign_in_rate_limit_address=1)
    assert wait(busy, "nina_bio") == ("too_many_requests", "60")


def test_a_change_ends_the_session_of_the_device_that_asked(make_client) -> None:
    """It gets another one: whoever knows the password maybe has the session too (D-160)."""
    client, thief = make_client(), make_client()
    assert client.post("/api/auth/sign-up", json=NINA).status_code == 201
    before = client.cookies["session"]
    thief.cookies["session"] = before
    assert thief.get("/api/me").json()["kind"] == "account"

    assert client.put("/api/auth/password", json=CHANGE).status_code == 204
    assert client.cookies["session"] != before
    assert thief.get("/api/me").json()["kind"] == "nobody"
    assert client.get("/api/me").json()["kind"] == "account"
