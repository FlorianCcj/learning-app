import json
from io import BytesIO
from uuid import uuid4
from zipfile import ZipFile

import pytest


def test_my_data_and_nobody_else_s(join, client) -> None:
    """CA-52, CA-39: my decks, cards, labels and progress; no detail of another person."""
    alice, sam = join("alice"), join("sam")
    profile = {"pseudonym": "sam", "first_name": "Samuel", "last_name": "Kane"}
    assert sam.put("/api/me/profile", json=profile).status_code == 204
    mine = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    card = alice.post(f"/api/decks/{mine}/cards", json={"front": "dérivée", "back": "pente"})
    rating = {"id": str(uuid4()), "card_id": card.json()["id"], "grade": "good"}
    assert alice.post("/api/ratings", json=rating).status_code == 200
    tags = {"names": ["Partiel"]}
    assert alice.put(f"/api/cards/{card.json()['id']}/labels", json=tags).status_code == 204
    assert alice.put(f"/api/decks/{mine}/labels", json=tags).status_code == 204
    theirs = sam.post("/api/decks", json={"name": "Chimie"}).json()["id"]
    sam.post(f"/api/decks/{theirs}/cards", json={"front": "H2O", "back": "eau"})
    shared = sam.post(f"/api/accesses/deck/{theirs}", json={"to": "alice", "right": "edit"})
    assert shared.status_code == 204
    assert alice.get(f"/api/decks/{theirs}").status_code == 200
    answer = alice.get("/api/me/export")
    assert answer.status_code == 200
    assert answer.headers["content-disposition"].startswith("attachment;")
    data = json.loads(answer.text)
    assert data["format"] == "learning-app-export"
    assert data["account"]["pseudonym"] == "alice"
    ((deck,),) = [data["decks"]]
    assert (deck["name"], deck["cards"][0]["front"]) == ("Analyse", "dérivée")
    assert [(p["deck"], p["part"]) for p in data["progress"]] == [("Analyse", "front")]
    assert data["ratings"][0]["grade"] == 3
    assert data["labels"] == [{"name": "Partiel", "kind": "objects"}]
    assert deck["labels"] == deck["cards"][0]["labels"] == ["Partiel"]
    for hidden in ("sam", "Samuel", "Kane", "sam@example.com", "Chimie"):
        assert hidden not in answer.text
    assert client.get("/api/me/export").status_code == 401


def test_a_deck_for_anki(join) -> None:
    """CA-53: whoever can read it; nobody else."""
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Été"}).json()["id"]
    alice.post(f"/api/decks/{deck}/cards", json={"front": "a", "back": "b"})
    answer = alice.get(f"/api/decks/{deck}/anki")
    assert answer.status_code == 200
    assert "filename*=UTF-8''%C3%89t%C3%A9.apkg" in answer.headers["content-disposition"]
    assert "collection.anki21" in ZipFile(BytesIO(answer.content)).namelist()
    assert sam.get(f"/api/decks/{deck}/anki").status_code == 404


def test_exporting_a_deck_needs_an_account(join, make_client) -> None:
    """CA-68, #23: as for a copy, someone without an account who reads by a link cannot export."""
    alice = join("alice")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    alice.post(f"/api/decks/{deck}/cards", json={"front": "f", "back": "b"})
    made = alice.post(f"/api/accesses/deck/{deck}/links", json={"days": 7, "max_uses": None})
    assert made.status_code == 200
    guest = make_client()
    assert (
        guest.post("/api/reading-links/open", json={"token": made.json()["token"]}).status_code
        == 200
    )
    assert guest.get(f"/api/decks/{deck}").status_code == 200
    assert guest.get(f"/api/decks/{deck}/anki").status_code == 401
    assert alice.get(f"/api/decks/{deck}/anki").status_code == 200


@pytest.mark.parametrize("path", ["/api/me/export", "/api/decks/{deck}/anki"])
def test_exports_count_as_writes(make_client, path: str) -> None:
    """#51: a file takes far more time to make than a page to read."""
    client = make_client(rate_limit_address=3)
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    answers = [client.get(path.format(deck=deck)).status_code for _ in range(3)]

    assert (answers[0] == 429, answers[-1]) == (False, 429)
    assert client.get("/api/decks").status_code == 200
