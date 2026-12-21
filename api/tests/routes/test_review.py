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
    review = client.get(f"/api/decks/{deck}/review?mode=learn").json()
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
    assert client.get(f"/api/decks/{deck}/review?mode=learn").json() == review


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
    assert len(client.get(f"/api/decks/{deck}/review?mode=learn").json()["cards"]) == 1


def test_i_see_where_i_am_in_each_deck(client: TestClient) -> None:
    """CA-72."""
    deck, card = deck_with_a_card(client)
    client.post("/api/ratings", json={"id": str(uuid4()), "card_id": card, "grade": "again"})
    counts = {"due": 0, "new": 0, "fragile": 1, "known": 0, "suspended": 0}

    assert client.get("/api/review/decks").json() == {
        "decks": [{"id": deck, "name": "Biologie", "card_count": 1, "counts": counts}],
        "new_cards_per_session": 20,
    }
    assert client.get(f"/api/decks/{deck}/review").json()["counts"] == counts
    assert len(client.get("/api/review").json()["cards"]) == 1


def test_i_set_a_card_aside_and_back(client: TestClient) -> None:
    deck, card = deck_with_a_card(client)
    cram = f"/api/decks/{deck}/review?mode=cram"

    assert client.put(f"/api/cards/{card}/suspension").status_code == 204
    assert client.get(cram).json()["cards"] == []
    assert client.delete(f"/api/cards/{card}/suspension").status_code == 204
    assert len(client.get(cram).json()["cards"]) == 1
    assert client.delete(f"/api/cards/{card}/progress").status_code == 204


def test_a_card_of_someone_else_cannot_be_set_aside(make_client: MakeClient) -> None:
    lea, hugo, visitor = make_client(), make_client(), make_client()
    _, card = deck_with_a_card(lea)
    deck_with_a_card(hugo)

    for who in (hugo, visitor):
        for method, path in [
            ("PUT", "suspension"),
            ("DELETE", "suspension"),
            ("DELETE", "progress"),
        ]:
            answer = who.request(method, f"/api/cards/{card}/{path}")
            assert (answer.status_code, answer.json()) == (404, {"detail": "card_not_found"})


def test_the_number_of_new_cards_has_limits(client: TestClient, make_client: MakeClient) -> None:
    deck_with_a_card(client)
    url = "/api/review/settings"

    assert client.put(url, json={"new_cards_per_session": 5}).status_code == 204
    assert client.get("/api/review/decks").json()["new_cards_per_session"] == 5
    for wrong in (0, -1, 1001, "many"):
        assert client.put(url, json={"new_cards_per_session": wrong}).status_code == 422
    assert make_client().put(url, json={"new_cards_per_session": 5}).status_code == 401


@pytest.mark.parametrize("query", ["mode=perfect", "size=0", "size=1001"])
def test_a_malformed_choice_is_refused(client: TestClient, query: str) -> None:
    assert client.get(f"/api/review?{query}").status_code == 422
