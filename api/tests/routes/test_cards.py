from uuid import uuid7

from fastapi.testclient import TestClient

CLOZE = {"kind": "cloze", "front": "L'{{c1::ADN}} est dans le {{c2::noyau}}.", "back": ""}


def new_card(client: TestClient, card: dict) -> tuple[str, dict]:
    deck = client.post("/api/decks", json={"name": "Biologie"}).json()["id"]
    answer = client.post(f"/api/decks/{deck}/cards", json=card)
    assert answer.status_code == 201
    return deck, answer.json()


def test_the_preview_saves_nothing_and_needs_no_session(client: TestClient) -> None:
    answer = client.post("/api/cards/preview", json=CLOZE)

    assert answer.status_code == 200
    assert answer.json()[0] == {
        "question": "L'[…] est dans le noyau.",
        "answer": "L'==ADN== est dans le noyau.",
        "extra": "",
    }
    assert "set-cookie" not in answer.headers


def test_i_review_change_then_delete_a_card(client: TestClient) -> None:
    deck, card = new_card(client, CLOZE)
    [first, second] = client.get(f"/api/decks/{deck}/review?mode=learn").json()["cards"]
    assert (first["part"], second["front"]) == ("c1", "L'ADN est dans le […].")
    rating = {"id": str(uuid7()), "card_id": card["id"], "part": "c2", "grade": "good"}
    assert client.post("/api/ratings", json=rating).json()["part"] == "c2"

    url = f"/api/cards/{card['id']}"
    assert client.get(url).json() == {
        "id": card["id"],
        "deck_id": deck,
        "reviewers": 1,
        "version": 1,
        "deck_name": "Biologie",
        **CLOZE,
    }
    change = {"kind": "one_way", "front": "Q", "back": "R"}
    assert client.put(url, json=change).status_code == 204
    assert client.get(url).json()["reviewers"] == 0
    stale = client.put(url, json={**CLOZE, "version": 1})
    assert (stale.status_code, stale.json()["detail"]) == (409, "card_changed")
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.delete(f"/api/decks/{deck}").status_code == 204
    assert client.get("/api/decks").json() == []


def test_someone_else_is_refused(make_client) -> None:
    lea, hugo = make_client(), make_client()
    deck, card = new_card(lea, CLOZE)
    new_card(hugo, CLOZE)
    url = f"/api/cards/{card['id']}"

    for answer in (hugo.get(url), hugo.put(url, json=CLOZE), hugo.delete(url)):
        assert (answer.status_code, answer.json()) == (404, {"detail": "card_not_found"})
    assert hugo.delete(f"/api/decks/{deck}").status_code == 404
    assert lea.get(url).status_code == 200
