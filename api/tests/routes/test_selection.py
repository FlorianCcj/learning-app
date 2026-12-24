"""The same action on several cards, over HTTP."""

from uuid import uuid7

from fastapi.testclient import TestClient
from tests.routes.test_cards import CLOZE, new_card


def test_i_correct_move_then_delete_cards(client: TestClient) -> None:
    deck, card = new_card(client, CLOZE)
    other, _ = new_card(client, CLOZE)
    chosen = {"card_ids": [card["id"]]}
    assert client.post("/api/selection/reviewers", json=chosen).json() == {"count": 0}
    correction = {"id": card["id"], "kind": "one_way", "front": "Q", "back": "R", "version": 1}
    done = {"done": [card["id"]], "refused": []}
    assert client.post("/api/selection/correct", json={"cards": [correction]}).json() == done
    stale = client.post("/api/selection/correct", json={"cards": [{**correction, "front": "Z"}]})
    assert stale.json()["refused"] == [{"id": card["id"], "code": "card_changed", "limit": None}]

    for action, more in (
        ("suspend", {}),
        ("label", {"names": ["x"]}),
        ("move", {"deck_id": other}),
    ):
        assert client.post(f"/api/selection/{action}", json={**chosen, **more}).json() == done
    assert client.get(f"/api/decks/{deck}/cards").json() == []
    deleted = client.post("/api/selection/delete", json=chosen).json()
    assert deleted == {**done, "undo_seconds": 10}
    assert client.post("/api/selection/restore", json=chosen).json() == done
    assert len(client.get(f"/api/decks/{other}/cards").json()) == 2


def test_someone_else_is_refused(make_client) -> None:
    lea, hugo = make_client(), make_client()
    deck, card = new_card(lea, CLOZE)
    own, _ = new_card(hugo, CLOZE)
    chosen = {"card_ids": [card["id"]]}
    refused = [{"id": card["id"], "code": "card_not_found", "limit": None}]
    for action, more in (
        ("suspend", {}),
        ("label", {"names": ["x"]}),
        ("move", {"deck_id": own}),
        ("delete", {}),
        ("restore", {}),
    ):
        answer = hugo.post(f"/api/selection/{action}", json={**chosen, **more}).json()
        assert (answer["done"], answer["refused"]) == ([], refused)
    assert hugo.post("/api/selection/reviewers", json=chosen).status_code == 404
    into_hers = {**chosen, "deck_id": deck}
    assert hugo.post("/api/selection/move", json=into_hers).status_code == 404


def test_a_request_stays_short(client: TestClient) -> None:
    for count in (0, 501):
        ids = [str(uuid7()) for _ in range(count)]
        assert client.post("/api/selection/delete", json={"card_ids": ids}).status_code == 422
