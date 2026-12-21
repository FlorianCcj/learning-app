from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient


def test_an_exam_on_the_network(client: TestClient, make_client) -> None:
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    client.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"})
    draft = {"exam_on": str((datetime.now(UTC) + timedelta(days=10)).date()), "deck_ids": [deck]}
    assert client.post("/api/exams/preview", json=draft).json()["load"]["new_per_day"] == 1
    url = "/api/exams/" + client.post("/api/exams", json=draft | {"name": "Partiel"}).json()["id"]

    assert client.get(url).json()["decks"] == ["Bio"]
    assert client.get("/api/exams").json()[0]["name"] == "Partiel"
    review = client.get(f"{url}/review").json()
    assert [card["front"] for card in review["cards"]] == ["Q"]
    assert review["brought_back_after"] == client.get(url).json()["days_left"]

    other = make_client()
    other.post("/api/decks", json={"name": "Autre"})
    for path in (url, f"{url}/review"):
        answer = other.get(path)
        assert (answer.status_code, answer.json()) == (404, {"detail": "exam_not_found"})
    assert other.delete(url).status_code == 404
    assert client.delete(url).status_code == 204
