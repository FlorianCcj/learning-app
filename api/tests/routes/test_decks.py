"""The same rules, seen from the network: what a browser or a curious person can obtain."""

from collections.abc import Callable
from uuid import uuid7

import pytest
from fastapi.testclient import TestClient

MakeClient = Callable[..., TestClient]
CARD = {"front": "Où se trouve l'ADN ?", "back": "Dans le noyau"}


def new_deck(client: TestClient, name: str = "Biologie") -> str:
    answer = client.post("/api/decks", json={"name": name})
    assert answer.status_code == 201
    return answer.json()["id"]


def test_i_create_a_deck_and_a_card_without_an_account(client: TestClient) -> None:
    deck = new_deck(client)
    card = client.post(f"/api/decks/{deck}/cards", json=CARD)

    assert card.status_code == 201
    mine = {
        "right": "create",
        "creator": None,
        "in_review": True,
        "shared": False,
        "copied_from": None,
        "erased_in_days": None,
        "kept": False,
    }
    assert client.get("/api/decks").json() == [
        {"id": deck, "name": "Biologie", "card_count": 1} | mine
    ]
    assert client.get(f"/api/decks/{deck}").json()["card_count"] == 1
    assert client.get(f"/api/decks/{deck}/cards").json() == [card.json()]
    assert {name: card.json()[name] for name in CARD} == CARD


def test_a_simple_visit_opens_no_session(client: TestClient) -> None:
    answer = client.get("/api/decks")

    assert (answer.status_code, answer.json()) == (200, [])
    assert "set-cookie" not in answer.headers


@pytest.mark.parametrize(
    ("address", "secure"), [("http://localhost:3000", False), ("https://example.test", True)]
)
def test_the_session_cookie_is_protected(make_client: MakeClient, address, secure) -> None:
    client = make_client(public_url=address)
    answer = client.post("/api/decks", json={"name": "Biologie"}, headers={"origin": address})
    cookie = answer.headers["set-cookie"].lower()

    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "path=/" in cookie
    assert ("secure" in cookie) is secure
    assert client.cookies["session"] not in answer.text


def requests(deck: object) -> list[tuple[str, str, dict | None]]:
    return [
        ("GET", f"/api/decks/{deck}", None),
        ("GET", f"/api/decks/{deck}/cards", None),
        ("POST", f"/api/decks/{deck}/cards", CARD),
    ]


def test_the_deck_of_someone_else_looks_like_no_deck(make_client: MakeClient) -> None:
    lea, hugo, visitor = make_client(), make_client(), make_client()
    deck = new_deck(lea)
    new_deck(hugo)

    for who in (hugo, visitor):
        for (method, url, body), (_, unknown, _) in zip(
            requests(deck), requests(uuid7()), strict=True
        ):
            answer = who.request(method, url, json=body)
            nothing = who.request(method, unknown, json=body)
            assert (answer.status_code, answer.json()) == (404, {"detail": "deck_not_found"})
            assert (nothing.status_code, nothing.json()) == (404, {"detail": "deck_not_found"})
            assert "set-cookie" not in answer.headers
        assert deck not in who.get("/api/decks").text
    assert lea.get(f"/api/decks/{deck}/cards").json() == []


def test_a_refusal_is_a_code_with_its_limit(client: TestClient) -> None:
    empty = client.post("/api/decks", json={"name": " "})
    long = client.post("/api/decks", json={"name": "x" * 101})

    assert (empty.status_code, empty.json()) == (422, {"detail": "name_empty"})
    assert (long.status_code, long.json()) == (422, {"detail": "name_too_long", "limit": 100})


@pytest.mark.parametrize(
    ("url", "body"),
    [("/api/decks", {}), ("/api/decks", {"name": 3}), ("/api/decks/not-an-id/cards", CARD)],
)
def test_a_malformed_request_is_a_code_and_repeats_nothing(client, url, body) -> None:
    answer = client.post(url, json=body)

    assert (answer.status_code, answer.json()) == (422, {"detail": "invalid_request"})


def test_without_anonymous_use_an_account_is_needed(make_client: MakeClient) -> None:
    answer = make_client(anonymous_enabled=False).post("/api/decks", json={"name": "Biologie"})

    assert (answer.status_code, answer.json()) == (401, {"detail": "account_required"})
    assert "set-cookie" not in answer.headers
