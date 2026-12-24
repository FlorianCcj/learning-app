from uuid import uuid4

from fastapi.testclient import TestClient


def test_labels_on_the_network(client: TestClient, make_client) -> None:
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    card = client.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"}).json()["id"]
    assert client.put(f"/api/cards/{card}/labels", json={"names": ["Partiel"]}).status_code == 204
    assert client.put(f"/api/decks/{deck}/labels", json={"names": ["Partiel"]}).status_code == 204
    [label] = client.get("/api/labels").json()

    assert (label["name"], label["item_count"]) == ("Partiel", 2)
    assert client.get(f"/api/decks/{deck}/labels").json() == {
        "deck": [{"id": label["id"], "name": "Partiel"}],
        "cards": {card: ["Partiel"]},
        "folders": [],
    }
    url = f"/api/labels/{label['id']}"
    assert client.get(f"{url}/review?mode=learn").json()["cards"][0]["front"] == "Q"
    assert client.get(url).json()["decks"][0]["card_count"] == 1

    other = make_client()
    other.post("/api/decks", json={"name": "Autre"})
    for path in (url, f"{url}/review"):
        answer = other.get(path)
        assert (answer.status_code, answer.json()) == (404, {"detail": "label_not_found"})
    assert "Partiel" not in other.get("/api/labels").text
    assert client.put(url, json={"name": "Examen"}).status_code == 204
    assert client.delete(url).status_code == 204
    assert client.get("/api/labels").json() == []


def test_lists_have_a_size(client: TestClient) -> None:
    """#50: a request that would write for minutes is refused at once."""
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    card = client.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"}).json()["id"]
    names, ids = [f"n{n}" for n in range(101)], [str(uuid4()) for _ in range(501)]
    labels = [{"labels": {key: names}} for key in ("deck", "public_tags", "all_cards")]
    exam = {"exam_on": "2027-01-10"}
    for method, path, body in (
        ("PUT", f"/api/cards/{card}/labels", {"names": names}),
        ("PUT", f"/api/decks/{deck}/labels", {"names": names}),
        ("POST", "/api/selection/label", {"card_ids": [card], "names": names}),
        *(("POST", f"/api/imports/{uuid4()}/confirmation", body) for body in labels),
        ("POST", "/api/exams/preview", exam | {"deck_ids": ids}),
        ("POST", "/api/exams/preview", exam | {"label_ids": ids}),
    ):
        answer = client.request(method, path, json=body)
        assert (answer.status_code, answer.json()) == (422, {"detail": "invalid_request"}), path
    body = {"names": names[:100]}
    assert client.put(f"/api/cards/{card}/labels", json=body).status_code == 204


def test_a_name_has_a_greatest_size(client: TestClient) -> None:
    """Refused by the model, before anything reads it. A name a little too long keeps the answer
    that says how long it can be."""
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    card = client.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"}).json()["id"]
    body = {"names": ["Partiel"]}
    assert client.put(f"/api/cards/{card}/labels", json=body).status_code == 204
    label = client.get("/api/labels").json()[0]["id"]
    selected, account = {"card_ids": [card]}, {"age_declared": True, "pseudonym": "sam"}
    confirmation = f"/api/imports/{uuid4()}/confirmation"
    for method, path, make in (
        ("PUT", f"/api/cards/{card}/labels", lambda name: {"names": [name]}),
        ("PUT", f"/api/decks/{deck}/labels", lambda name: {"names": [name]}),
        ("POST", "/api/selection/label", lambda name: selected | {"names": [name]}),
        ("POST", confirmation, lambda name: {"labels": {"deck": [name]}}),
        ("POST", confirmation, lambda name: {"labels": {"public_tags": [name]}}),
        ("POST", confirmation, lambda name: {"labels": {"all_cards": [name]}}),
        ("POST", confirmation, lambda name: {"deck_name": name}),
        ("PUT", f"/api/decks/{deck}/publication", lambda name: {"public_tags": [name]}),
        ("GET", "/api/catalog", lambda name: {"tags": [name]}),
        ("PUT", f"/api/labels/{label}", lambda name: {"name": name}),
        ("POST", "/api/decks", lambda name: {"name": name}),
        ("POST", f"/api/cards/{card}/copy", lambda name: {"deck_name": name}),
        ("POST", "/api/groups", lambda name: {"name": name}),
        ("PUT", f"/api/groups/{uuid4()}", lambda name: {"name": name}),
        ("POST", "/api/exams", lambda name: {"exam_on": "2027-01-10", "name": name}),
        ("PUT", "/api/me/profile", lambda name: {"pseudonym": name}),
        ("PUT", "/api/me/profile", lambda name: {"pseudonym": "sam", "first_name": name}),
        ("PUT", "/api/me/profile", lambda name: {"pseudonym": "sam", "last_name": name}),
        ("POST", "/api/auth/mock", lambda name: {"email": name * 2}),
        ("POST", "/api/auth/account", lambda name: account | {"pseudonym": name}),
        ("POST", "/api/auth/account", lambda name: account | {"first_name": name}),
        ("POST", "/api/auth/account", lambda name: account | {"last_name": name}),
    ):
        sent = "params" if method == "GET" else "json"
        answer = client.request(method, path, **{sent: make("a" * 201)})
        assert (answer.status_code, answer.json()) == (422, {"detail": "invalid_request"}), path

    path = f"/api/cards/{card}/labels"
    answer = client.put(path, json={"names": ["a" * 51]})
    assert (answer.status_code, answer.json()) == (422, {"detail": "label_too_long", "limit": 50})
    # Spaces around it do not count, as before.
    assert client.put(path, json={"names": [f"  {'a' * 50}  "]}).status_code == 204
    answer = client.post("/api/decks", json={"name": "a" * 101})
    assert (answer.status_code, answer.json()) == (422, {"detail": "name_too_long", "limit": 100})
