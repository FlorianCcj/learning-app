"""CA-04 and CA-08, seen from the network."""

from collections.abc import Callable
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

MakeClient = Callable[..., TestClient]


def deck_with_a_card(client: TestClient) -> tuple[str, str]:
    deck = client.post("/api/decks", json={"name": "Biologie"}).json()["id"]
    card = client.post(f"/api/decks/{deck}/cards", json={"front": "ADN ?", "back": "Noyau"})
    return deck, card.json()["id"]


def test_i_review_a_card_and_take_my_rating_back(client: TestClient) -> None:
    deck, card = deck_with_a_card(client)
    review = client.get(f"/api/decks/{deck}/review").json()
    [offered] = review["cards"]
    assert (offered["id"], offered["front"], offered["back"]) == (card, "ADN ?", "Noyau")
    assert offered["returns"]["again"] == {"unit": "minute", "count": 10}
    assert offered["returns"]["good"]["unit"] == "day"
    assert (review["first_time"], review["next_return"]) == (True, None)

    rating = {"id": str(uuid4()), "card_id": card, "grade": "good"}
    assert client.post("/api/ratings", json=rating).status_code == 200
    ended = client.get(f"/api/decks/{deck}/review").json()
    days = offered["returns"]["good"]["count"]
    assert (ended["cards"], ended["next_return"]) == ([], {"days": days, "count": 1})

    undone = client.delete(f"/api/ratings/{rating['id']}")
    assert (undone.status_code, undone.json()) == (200, offered)
    assert client.get(f"/api/decks/{deck}/review").json() == review


def test_the_review_of_someone_else_does_not_exist(make_client: MakeClient) -> None:
    lea, hugo, visitor = make_client(), make_client(), make_client()
    deck, card = deck_with_a_card(lea)
    deck_with_a_card(hugo)
    rating = {"id": str(uuid4()), "card_id": card, "grade": "good"}
    lea.post("/api/ratings", json=rating)

    for who in (hugo, visitor):
        for answer, code in [
            (who.get(f"/api/decks/{deck}/review"), "deck_not_found"),
            (who.post("/api/ratings", json=rating | {"id": str(uuid4())}), "card_not_found"),
            (who.delete(f"/api/ratings/{rating['id']}"), "rating_not_found"),
        ]:
            assert (answer.status_code, answer.json()) == (404, {"detail": code})
    assert lea.delete(f"/api/ratings/{rating['id']}").status_code == 200


@pytest.mark.parametrize("change", [{"grade": "perfect"}, {"grade": 3}, {"id": "1"}])
def test_a_malformed_rating_is_refused(client: TestClient, change: dict) -> None:
    _, card = deck_with_a_card(client)
    rating = {"id": str(uuid4()), "card_id": card, "grade": "good"} | change
    answer = client.post("/api/ratings", json=rating)

    assert (answer.status_code, answer.json()) == (422, {"detail": "invalid_request"})


def test_another_site_cannot_rate_for_me(client: TestClient) -> None:
    deck, card = deck_with_a_card(client)
    rating = {"id": str(uuid4()), "card_id": card, "grade": "easy"}
    answer = client.post("/api/ratings", json=rating, headers={"origin": "https://evil.example"})

    assert answer.status_code == 403
    assert len(client.get(f"/api/decks/{deck}/review").json()["cards"]) == 1
