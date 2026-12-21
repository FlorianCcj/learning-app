"""Another site cannot write in the name of a person who is signed in here (TAD, section 7)."""

import pytest
from fastapi.testclient import TestClient

from learning_app_api.auth.origin import origin_of

REFUSED = (403, {"detail": "wrong_origin"})


@pytest.mark.parametrize(
    "origin",
    [
        "https://evil.example",
        "http://localhost:3000.evil.example",
        "https://localhost:3000",
        "http://localhost:3001",
        "null",
        "",
    ],
)
def test_a_write_from_another_site_is_refused(client: TestClient, origin: str) -> None:
    answer = client.post("/api/decks", json={"name": "Biologie"}, headers={"origin": origin})

    assert (answer.status_code, answer.json()) == REFUSED
    assert client.get("/api/decks").json() == []


def test_a_write_that_hides_its_origin_is_refused(client: TestClient) -> None:
    del client.headers["origin"]
    answer = client.post("/api/decks", json={"name": "Biologie"})

    assert (answer.status_code, answer.json()) == REFUSED


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE"])
def test_every_kind_of_write_is_covered(client: TestClient, method: str) -> None:
    answer = client.request(method, "/api/anything", headers={"origin": "https://evil.example"})

    assert (answer.status_code, answer.json()) == REFUSED


def test_reading_needs_no_origin(client: TestClient) -> None:
    del client.headers["origin"]

    assert client.get("/api/health").status_code == 200


@pytest.mark.parametrize(
    ("address", "origin"),
    [
        ("http://localhost:3000", "http://localhost:3000"),
        ("https://Example.test/", "https://example.test"),
        ("https://example.test:443/app", "https://example.test"),
        ("https://example.test:8443", "https://example.test:8443"),
    ],
)
def test_the_origin_is_the_one_a_browser_sends(make_settings, address: str, origin: str) -> None:
    assert origin_of(make_settings(public_url=address).public_url) == origin
