import pytest
from sqlalchemy import text

from learning_app_api.store.engine import Database

ACCOUNT = {"age_declared": True, "pseudonym": "nina"}


def test_the_fake_google_works_offline(client) -> None:
    client.post("/api/decks", json={"name": "Bio"})
    started = client.get("/api/auth/start", follow_redirects=False)
    assert started.headers["location"] == "/sign-in/mock"
    entered = client.post("/api/auth/mock", json={"email": "nina@example.com"})
    assert entered.json() == {"destination": "/sign-in/welcome"}
    refused = client.post("/api/auth/account", json=ACCOUNT | {"age_declared": False})
    assert (refused.status_code, refused.json()) == (
        422,
        {"detail": "age_not_declared", "limit": 15},
    )
    assert client.post("/api/auth/account", json=ACCOUNT).json() == {
        "destination": "/decks?added=1"
    }
    assert [deck["name"] for deck in client.get("/api/decks").json()] == ["Bio"]


def test_the_session_changes_when_someone_signs_in(client) -> None:
    client.post("/api/decks", json={"name": "Bio"})
    before = client.cookies["session"]
    client.post("/api/auth/mock", json={"email": "nina@example.com"})
    client.post("/api/auth/account", json=ACCOUNT)

    assert client.cookies["session"] != before


def test_the_fake_google_only_exists_in_its_mode(make_client) -> None:
    for mode in (
        {"auth_mode": "off"},
        {"auth_mode": "google", "google_client_id": "a", "google_client_secret": "b"},
    ):
        answer = make_client(**mode).post("/api/auth/mock", json={"email": "a@example.com"})
        assert answer.status_code == 404


def test_without_authentication_everyone_is_the_test_person(make_client) -> None:
    client = make_client(auth_mode="off")
    assert client.get("/api/me").json()["profile"]["pseudonym"] == "test"
    client.post("/api/decks", json={"name": "Bio"})
    assert len(make_client(auth_mode="off").get("/api/decks").json()) == 1


def test_nothing_is_created_without_google(client) -> None:
    for cookie in ("", "sign_in=forged"):
        answer = client.post("/api/auth/account", json=ACCOUNT, headers={"cookie": cookie})
        assert (answer.status_code, answer.json()) == (404, {"detail": "sign_in_expired"})


def test_what_the_browser_keeps_is_unreadable(client) -> None:
    client.post("/api/auth/mock", json={"email": "nina@example.com"})
    assert "nina" not in client.cookies["sign_in"]


@pytest.mark.parametrize("limit", ["rate_limit_session", "rate_limit_address"])
def test_too_many_writes_are_refused_for_a_while(make_client, limit: str) -> None:
    client = make_client(**{limit: 2})
    client.cookies.set("session", "x")
    answers = [client.post("/api/decks", json={"name": "Bio"}).status_code for _ in range(4)]
    refused = client.post("/api/decks", json={"name": "Bio"})

    assert 201 in answers
    assert (refused.status_code, refused.json()) == (429, {"detail": "too_many_requests"})
    assert refused.headers["retry-after"] == "60"
    assert client.get("/api/decks").status_code == 200


def test_the_address_is_read_where_the_proxy_writes_it(make_client) -> None:
    client = make_client(rate_limit_address=1, client_ip_header="x-real-ip")
    for address, status in (("1.1.1.1", 201), ("2.2.2.2", 201), ("1.1.1.1", 429)):
        client.cookies.clear()
        answer = client.post("/api/decks", json={"name": "Bio"}, headers={"x-real-ip": address})
        assert answer.status_code == status


def test_a_write_without_the_address_header_is_counted_too(make_client) -> None:
    """#32: without it, nobody would be limited by address."""
    client = make_client(rate_limit_address=1, client_ip_header="x-real-ip")
    answers = []
    for _ in range(2):
        client.cookies.clear()
        answers.append(client.post("/api/decks", json={"name": "Bio"}).status_code)

    assert answers == [201, 429]


def test_no_address_is_kept(make_client, database_url: str) -> None:
    client = make_client(client_ip_header="x-real-ip")
    client.post("/api/decks", json={"name": "Bio"}, headers={"x-real-ip": "203.0.113.7"})
    with Database(database_url).read() as session:
        keys = session.execute(text("SELECT key FROM request_counts")).scalars().all()

    assert len(keys) == 1
    assert "203.0.113.7" not in keys[0]
