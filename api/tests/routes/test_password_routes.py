"""s46: signing up and signing in with a password, through the API (D-159)."""

import json
import logging
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.kdf import argon2
from fastapi.testclient import TestClient
from tests.test_password_mode import PRODUCTION, why_refused
from tests.whole_database import places_of

from learning_app_api.config import Settings
from learning_app_api.main import create_app
from learning_app_api.services import passwords
from learning_app_api.store.engine import Database
from learning_app_api.store.migrate import migrate

PASSWORD = "quatre-chevaux-verts-42"  # noqa: S105 - made up for these tests
NINA = {
    "age_declared": True,
    "pseudonym": "nina_bio",
    "email": "nina@example.com",
    "password": PASSWORD,
}
# Memory in KiB, passes and lanes (D-164).
ONE_FINGERPRINT = [(19456, 2, 1)]


def test_ac1_production_starts_without_google_and_offers_a_password(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    # Its own file, even in `make test-turso`: production refuses the http:// of that server.
    database_url = f"sqlite:///{tmp_path / 'production.db'}"
    migrate(database_url)
    # AUTH_MODE is not set either: nothing to know before the first start.
    production = PRODUCTION | {"database_url": database_url}
    assert why_refused(**production) == ""
    app = create_app(Settings(**production))

    def browser() -> TestClient:
        address = "https://example.org"
        return TestClient(app, base_url=address, headers={"origin": address})

    instance = browser().get("/api/instance").json()
    offered = {name: instance.get(name) for name in ("password_sign_in", "google_sign_in")}
    assert offered == {"password_sign_in": True, "google_sign_in": False}
    assert instance["fake_sign_in"] is False
    started = browser().get("/api/auth/start", follow_redirects=False)
    assert started.headers["location"].partition("?")[0] == "/sign-in"
    assert browser().post("/api/auth/sign-up", json=NINA).is_success
    nina = browser()
    typed = {"identifier": "nina_bio", "password": PASSWORD}
    assert nina.post("/api/auth/sign-in", json=typed).is_success
    assert nina.get("/api/me").json()["profile"]["pseudonym"] == "nina_bio"


def record_fingerprints(monkeypatch: pytest.MonkeyPatch) -> list[tuple[int, int, int]]:
    """The cost of each Argon2id computation, which still takes place."""
    real, done = argon2.Argon2id, []

    class Recorded:
        def __init__(self, **options: int) -> None:
            self._real = real(**options)
            self._cost = (options["memory_cost"], options["iterations"], options["lanes"])

        def __getattr__(self, name: str) -> object:
            done.append(self._cost)
            return getattr(self._real, name)

        @staticmethod
        def verify_phc_encoded(secret: bytes, phc_encoded: str, *more: bytes) -> None:
            costs = dict(one.split("=") for one in phc_encoded.split("$")[3].split(","))
            done.append((int(costs["m"]), int(costs["t"]), int(costs["p"])))
            real.verify_phc_encoded(secret, phc_encoded, *more)

    # However the service imports it.
    monkeypatch.setattr(argon2, "Argon2id", Recorded)
    monkeypatch.setattr(passwords, "Argon2id", Recorded, raising=False)
    return done


def test_ac7_an_unknown_account_and_a_wrong_password_get_the_same_answer(
    make_client, join, monkeypatch: pytest.MonkeyPatch
) -> None:
    signed_up = make_client().post("/api/auth/sign-up", json=NINA)
    join("sam_google")
    done = record_fingerprints(monkeypatch)

    answers, work = {}, {}
    # Nobody; an account of the fake Google, which has no password; the wrong password.
    for identifier in ("personne", "sam_google", "nina_bio"):
        done.clear()
        typed = {"identifier": identifier, "password": "trois-vaches-bleues-17"}
        answer = make_client().post("/api/auth/sign-in", json=typed)
        answers[identifier] = (answer.status_code, answer.content, sorted(answer.headers.items()))
        work[identifier] = list(done)

    assert [(status, json.loads(body)) for status, body, _ in answers.values()] == [
        (422, {"detail": "sign_in_wrong"})
    ] * 3
    assert answers["personne"] == answers["sam_google"] == answers["nina_bio"]
    # As long to answer: the duration would tell which accounts exist.
    assert work == dict.fromkeys(answers, ONE_FINGERPRINT)
    # The third one was refused for its password, and nothing else.
    assert signed_up.is_success
    right = {"identifier": "nina_bio", "password": PASSWORD}
    assert make_client().post("/api/auth/sign-in", json=right).is_success


def test_ac9_the_password_is_nowhere_and_its_fingerprint_only_in_the_database(
    make_client, database_url: str, caplog: pytest.LogCaptureFixture, capfd
) -> None:
    caplog.set_level(logging.DEBUG)
    nina = make_client()
    accepted = [
        make_client().post("/api/auth/sign-up", json=NINA),
        nina.post("/api/auth/sign-in", json={"identifier": "nina_bio", "password": PASSWORD}),
        nina.get("/api/me"),
        nina.get("/api/me/export"),
    ]
    refused = [
        # Malformed: a field too few, then a password that is not a text.
        make_client().post("/api/auth/sign-up", json={"password": PASSWORD}),
        make_client().post("/api/auth/sign-in", json={"identifier": "x", "password": [PASSWORD]}),
        # Well formed, and refused by a rule.
        make_client().post("/api/auth/sign-up", json=NINA | {"email": "nina"}),
        make_client().post("/api/auth/sign-in", json={"identifier": "x", "password": PASSWORD}),
    ]
    database = Database(database_url)

    assert places_of(database, "$argon2id$") == {("users", "password_hash")}
    assert places_of(database, PASSWORD) == set()
    assert [answer.is_success for answer in accepted] == [True] * 4
    assert [answer.status_code for answer in refused] == [422] * 4
    assert json.loads(accepted[3].text)["account"]["pseudonym"] == "nina_bio"
    printed = capfd.readouterr()
    outside = [caplog.text, printed.out, printed.err]
    outside += [f"{answer.headers} {answer.text}" for answer in accepted + refused]
    for secret in (PASSWORD, "argon2", "password_hash"):
        assert [words for words in outside if secret in words] == []
