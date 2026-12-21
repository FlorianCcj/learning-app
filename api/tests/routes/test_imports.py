"""What the network sees of an import."""

from urllib.parse import quote
from uuid import uuid7

from fastapi.testclient import TestClient


def send(client: TestClient, content: bytes, name: str = "été.csv", **params):
    return client.post(
        "/api/imports", content=content, headers={"x-file-name": quote(name)}, params=params
    )


def test_a_visitor_imports_a_file(client: TestClient) -> None:
    preview = send(client, b"a;b\n;x\n")
    assert preview.status_code == 201
    assert preview.json()["deck_name"] == "été"
    assert preview.json()["notes"] == [{"reason": "front_empty", "line": 2, "text": "x"}]
    assert client.get(f"/api/imports/{preview.json()['id']}").json() == preview.json()

    report = client.post(
        f"/api/imports/{preview.json()['id']}/confirmation", json={"deck_name": "Été"}
    )
    assert report.status_code == 200
    deck = report.json()["deck_id"]
    (found,) = client.get("/api/decks").json()
    assert (found["id"], found["name"], found["card_count"]) == (deck, "Été", 1)


def test_a_file_that_is_too_big(make_client) -> None:
    client = make_client(import_max_mb=1)
    assert client.get("/api/instance").json()["import_max_mb"] == 1

    answer = send(client, b"a;b\n" * 250_001)
    assert (answer.status_code, answer.json()) == (422, {"detail": "file_too_big", "limit": 1})
    assert "set-cookie" not in answer.headers


def test_someone_else_gets_the_answer_of_an_unknown_import(make_client) -> None:
    lea, hugo = make_client(), make_client()
    draft = send(lea, b"secret;b\n").json()["id"]
    send(hugo, b"c;d\n")

    for client in (hugo, make_client()):
        for unknown in (draft, uuid7()):
            for answer in (
                client.get(f"/api/imports/{unknown}"),
                client.post(f"/api/imports/{unknown}/confirmation", json={"deck_name": "x"}),
            ):
                assert (answer.status_code, answer.json()) == (404, {"detail": "import_not_found"})


def test_another_site_cannot_send_a_file(client: TestClient) -> None:
    answer = client.post(
        "/api/imports",
        content=b"a;b",
        headers={"x-file-name": "a.csv", "origin": "https://evil.example"},
    )
    assert answer.status_code == 403


def test_an_anki_package_without_an_account(client) -> None:
    """CA-54: the browser gets a session, the decks arrive, the file is gone."""
    from tests.anki_files import BASIC, Note, apkg

    package = apkg([BASIC], {1: "Default", 5: "Anki::Mots"}, [Note(BASIC.id, ["a", "b"], 5)])
    answer = client.post("/api/imports/anki", content=package, headers={"x-file-name": "mots.apkg"})
    assert answer.status_code == 201
    (deck,) = answer.json()["decks"]
    assert (deck["name"], deck["created"]) == ("Anki::Mots", 1)
    assert client.get(f"/api/decks/{deck['id']}").status_code == 200
    refused = client.post("/api/imports/anki", content=b"x", headers={"x-file-name": "x.apkg"})
    assert (refused.status_code, refused.json()["detail"]) == (422, "anki_unreadable")
