"""s49: becoming an administrator with the install code, through the API (D-161)."""

from collections.abc import Callable
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from tests.routes.test_password_routes import NINA
from tests.routes.test_recovery_routes import OMAR, ZOE, everything, sign_up

from learning_app_api.config import Settings
from learning_app_api.main import create_app
from learning_app_api.routes import administrators

# Made up for these tests.
CODE = "an-install-code-for-the-tests-only"
USED = "another-install-code-for-the-tests"
ADMINISTRATOR = "/api/me/administrator"
DONE = (204, None)
CODE_WRONG = (422, {"detail": "install_code_wrong"})
TOO_LOW = (403, {"detail": "right_too_low"})


@pytest.fixture
def browser(make_client) -> Callable[..., TestClient]:
    """Each one has its own app: they share the database, and the secret that counts attempts."""

    def browser(**changes: object) -> TestClient:
        return make_client(**{"session_secret": "s" * 40} | changes)

    return browser


def become(client: TestClient, code: str, pseudonym: str = "nina_bio") -> Response:
    return client.post(ADMINISTRATOR, json={"pseudonym": pseudonym, "install_code": code})


def told(answer: Response) -> tuple[int, object]:
    return answer.status_code, answer.json() if answer.content else None


def is_admin(client: TestClient) -> bool:
    return client.get("/api/me").json()["profile"]["admin"]


def test_ac1_the_install_code_opens_the_moderation(browser) -> None:
    nina, omar = browser(install_code=CODE), browser(install_code=CODE)
    sign_up(nina)
    sign_up(omar, OMAR)

    def moderation(client: TestClient) -> list[object]:
        pages = ("/api/moderation/reports", "/api/moderation/removals")
        return [is_admin(client), *(told(client.get(page)) for page in pages)]

    closed, opened = [False, TOO_LOW, TOO_LOW], [True, (200, []), (200, [])]
    assert [moderation(nina), moderation(omar)] == [closed, closed]
    assert told(become(nina, CODE)) == DONE
    assert [moderation(nina), moderation(omar)] == [opened, closed]


def test_ac3_every_refused_code_gets_the_same_answer_and_attempts_are_limited(
    browser, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The wait is counted from the last attempt.
    moment = datetime.now(UTC)
    monkeypatch.setattr(administrators, "now", lambda: moment)
    for person in (NINA, OMAR, ZOE):
        sign_up(browser(), person)

    def signed_in(person: dict[str, object], **settings: object) -> TestClient:
        client = browser(**settings)
        typed = {"identifier": person["pseudonym"], "password": person["password"]}
        assert client.post("/api/auth/sign-in", json=typed).status_code == 200
        return client

    omar = signed_in(OMAR, install_code=USED)
    given = told(become(omar, USED, "omar")), is_admin(omar)

    # Three configurations of the same instance.
    with_code = signed_in(NINA, install_code=CODE)
    with_used = signed_in(NINA, install_code=USED)
    without = signed_in(NINA)
    refused = {
        case: become(client, typed)
        for case, client, typed in (
            # The capitals count.
            ("wrong", with_code, CODE.upper()),
            ("empty", with_code, ""),
            ("already used", with_used, USED),
            ("not configured", without, CODE),
            # Nothing typed is not the same as nothing configured.
            ("empty and not configured", without, ""),
        )
    }
    answers = {case: told(answer) for case, answer in refused.items()}
    assert answers == dict.fromkeys(refused, CODE_WRONG)
    # The headers too.
    whole = {case: everything(answer) for case, answer in refused.items()}
    assert whole == dict.fromkeys(refused, whole["wrong"])
    assert given == (DONE, True)

    # Each of the five counted. Even the right code is refused now, and the answer does not say
    # whether there is one.
    blocked = [become(client, CODE) for client in (with_code, without)]
    for answer in blocked:
        assert told(answer) == (429, {"detail": "install_code_blocked", "limit": 15})
        assert answer.headers["retry-after"] == "900"
    assert everything(blocked[0]) == everything(blocked[1])
    assert is_admin(with_code) is False

    # It was the right one, no refusal has spent it, and only Nina waits.
    zoe = signed_in(ZOE, install_code=CODE)
    assert told(become(zoe, CODE, "zoe")) == DONE
    assert is_admin(zoe) is True


def test_ac5_a_session_without_an_account_does_not_use_the_code(browser) -> None:
    guest, nobody = browser(install_code=CODE), browser(install_code=CODE)
    assert guest.post("/api/decks", json={"name": "Bio"}).status_code == 201
    assert guest.get("/api/me").json()["kind"] == "guest"

    # Once more than the attempts allowed.
    for client in (guest, nobody):
        answers = [told(become(client, CODE)) for _ in range(6)]
        assert answers == [(401, {"detail": "account_required"})] * 6

    # The same person, once they have an account: neither the code nor an attempt was spent.
    sign_up(guest)
    assert told(become(guest, CODE)) == DONE
    assert is_admin(guest) is True


def test_ac7_the_former_variable_names_nobody(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    # In the environment, as on an instance that still has it: `make_settings` would hide it.
    monkeypatch.setenv("ADMIN_GOOGLE_IDS", "mock:lina@example.com")
    address = "http://localhost:3000"
    app = create_app(
        Settings(
            app_env="development",
            auth_mode="mock",
            public_url=address,
            database_url=database_url,
            install_code=CODE,
        )
    )

    def arrive(pseudonym: str) -> TestClient:
        """With the fake Google, which gives the id `mock:<address>`."""
        client = TestClient(app, headers={"origin": address})
        client.post("/api/auth/mock", json={"email": f"{pseudonym}@example.com"})
        account = {"age_declared": True, "pseudonym": pseudonym}
        assert client.post("/api/auth/account", json=account).status_code == 201
        return client

    # The deck and the report of others: nothing but the role is missing.
    alice, sam, lina, omar = (arrive(name) for name in ("alice", "sam", "lina", "omar"))
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    assert alice.put(f"/api/decks/{deck}/publication", json={}).status_code == 204
    sent = sam.post(f"/api/decks/{deck}/reports", json={"category": "other", "text": "Copie"})
    report = sent.json()["id"]

    def moderate(client: TestClient) -> dict[str, int]:
        """In an order where an administrator can do everything."""
        answers = {
            "reports": client.get("/api/moderation/reports"),
            "removals": client.get("/api/moderation/removals"),
            "state": client.put(
                f"/api/moderation/reports/{report}/state", json={"state": "in_progress"}
            ),
            "comment": client.post(f"/api/reports/{report}/comments", json={"text": "Vu"}),
            "read a removal": client.get(f"/api/decks/{deck}/removal"),
            "remove": client.post(f"/api/moderation/decks/{deck}/removal", json={"reason": "Vu"}),
            "republish": client.put(f"/api/moderation/decks/{deck}/republish"),
        }
        return {asked: answer.status_code for asked, answer in answers.items()}

    # A report of someone else is not even said to exist.
    assert moderate(lina) == {
        "reports": 403,
        "removals": 403,
        "state": 403,
        "comment": 404,
        "read a removal": 403,
        "remove": 403,
        "republish": 403,
    }
    assert is_admin(lina) is False
    # The same requests, by someone who has the role.
    assert told(become(omar, CODE, "omar")) == DONE
    assert moderate(omar) == {
        "reports": 200,
        "removals": 200,
        "state": 204,
        "comment": 204,
        "read a removal": 200,
        "remove": 204,
        "republish": 204,
    }
