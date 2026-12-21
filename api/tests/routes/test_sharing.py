import pytest


@pytest.fixture
def join(make_client):
    """A browser signed in as a new person."""

    def join(pseudonym: str):
        client = make_client()
        client.post("/api/auth/mock", json={"email": f"{pseudonym}@example.com"})
        account = {"age_declared": True, "pseudonym": pseudonym}
        assert client.post("/api/auth/account", json=account).status_code == 201
        return client

    return join


def test_share_open_and_take_back(join) -> None:
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Bio"}).json()["id"]
    accesses = f"/api/accesses/deck/{deck}"
    assert alice.post(accesses, json={"to": "sam", "right": "read"}).status_code == 204

    found = sam.get(f"/api/decks/{deck}").json()
    assert (found["right"], found["creator"], found["in_review"]) == ("read", "alice", False)
    assert sam.put(f"/api/decks/{deck}/review").status_code == 204
    refused = sam.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"})
    assert (refused.status_code, refused.json()) == (403, {"detail": "right_too_low"})
    listed = alice.get(accesses)
    assert "example.com" not in listed.text
    assert listed.json()["giveable"] == ["read", "edit", "manage", "own"]
    access = listed.json()["entries"][1]["id"]
    assert alice.get(f"/api/grants/{access}/right-left").json()["right"] is None
    assert alice.delete(f"/api/grants/{access}").status_code == 204
    assert sam.get(f"/api/decks/{deck}").status_code == 404
    assert sam.delete(f"/api/grants/{access}").status_code == 404


def test_sharing_without_an_account_is_refused(client) -> None:
    deck = client.post("/api/decks", json={"name": "Bio"}).json()["id"]
    answer = client.post(f"/api/accesses/deck/{deck}", json={"to": "sam", "right": "read"})

    assert (answer.status_code, answer.json()) == (401, {"detail": "account_required"})


def test_the_same_answer_with_and_without_an_account(join) -> None:
    alice, _ = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Bio"}).json()["id"]
    answers = [
        alice.post(f"/api/accesses/deck/{deck}", json={"to": to, "right": "read"})
        for to in ("sam@example.com", "nobody@example.com")
    ]
    assert len({(answer.status_code, answer.text) for answer in answers}) == 1


def test_changing_ones_pseudonym(join) -> None:
    alice = join("alice")
    assert alice.put("/api/me/profile", json={"pseudonym": "alix"}).status_code == 204
    assert alice.get("/api/me").json()["profile"]["pseudonym"] == "alix"
