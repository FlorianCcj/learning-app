"""s48: opening one's account with a recovery code, through the API (D-159, D-160, D-165)."""

import logging
import re
from collections.abc import Callable
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from tests.routes.test_password_routes import (
    NINA,
    ONE_FINGERPRINT,
    PASSWORD,
    record_fingerprints,
)
from tests.services.test_recovery_codes import take_codes_away
from tests.whole_database import read_all

from learning_app_api.routes import auth
from learning_app_api.store.engine import Database

# Made up for these tests.
NEW = "nuages-gris-du-matin"
LATEST = "neige-douce-du-soir"
OMAR = NINA | {"pseudonym": "omar", "email": "omar@example.com"}
LOU = NINA | {"pseudonym": "lou", "email": "lou@example.com"}
ZOE = NINA | {"pseudonym": "zoe", "email": "zoe@example.com"}
# Four groups of four, without what is easy to mistake: 0, O, 1, I and L.
SHAPE = re.compile(r"[A-HJKMNP-Z2-9]{4}(-[A-HJKMNP-Z2-9]{4}){3}")
CODES = "/api/auth/recovery-codes"
CODE_WRONG = (422, {"detail": "recovery_wrong"})


@pytest.fixture
def browser(make_client) -> Callable[..., TestClient]:
    """Each one has its own app: they share the database, and the secret that opens the codes."""

    def browser(**changes: object) -> TestClient:
        return make_client(**{"session_secret": "s" * 40} | changes)

    return browser


def sign_up(client: TestClient, person: dict[str, object] = NINA) -> list[str]:
    answer = client.post("/api/auth/sign-up", json=person)
    assert answer.status_code == 201
    return answer.json()["recovery_codes"]


def recover(
    client: TestClient, identifier: str, code: object, new: str = NEW, **options: object
) -> Response:
    typed = {"identifier": identifier, "recovery_code": code, "new_password": new}
    return client.post("/api/auth/recovery", json=typed, **options)


def told(answer: Response) -> tuple[int, object]:
    return answer.status_code, answer.json()


def everything(answer: Response) -> tuple[int, bytes, list[tuple[str, str]]]:
    return answer.status_code, answer.content, sorted(answer.headers.items())


def test_ac1_signing_up_gives_the_codes_of_the_account(browser) -> None:
    nina = browser()
    codes = sign_up(nina)

    assert len(set(codes)) == len(codes) == 8
    assert [code for code in codes if not SHAPE.fullmatch(code)] == []
    # They are kept: the same ones later.
    seen = nina.post(CODES, json={"current_password": PASSWORD})
    assert told(seen) == (200, {"state": "ready", "recovery_codes": codes})


def test_ac2_a_code_opens_the_account_and_replaces_the_password_and_the_codes(browser) -> None:
    phone, laptop, omar = browser(), browser(), browser()

    def seen() -> list[str | None]:
        answers = [client.get("/api/me").json() for client in (phone, laptop, omar)]
        return [(me["profile"] or {}).get("pseudonym") for me in answers]

    def sign_in(password: str) -> tuple[int, str | None]:
        typed = {"identifier": "nina_bio", "password": password}
        answer = browser().post("/api/auth/sign-in", json=typed)
        return answer.status_code, answer.json().get("detail")

    first = sign_up(phone)
    sign_up(omar, OMAR)
    assert seen() == ["nina_bio", None, "omar"]
    assert len(set(first)) == 8

    opened = recover(laptop, "nina_bio", first[0])
    assert opened.status_code == 200
    assert seen() == [None, "nina_bio", "omar"]
    second = opened.json()["recovery_codes"]
    assert len(set(second)) == 8
    # The one that was used, and all the others with it.
    for old in first:
        assert told(recover(browser(), "nina_bio", old, LATEST)) == CODE_WRONG
    assert sign_in(PASSWORD) == (422, "sign_in_wrong")
    assert sign_in(NEW) == (200, None)
    assert seen() == [None, "nina_bio", "omar"]

    # With the address, and the code typed in another way.
    typed = second[-1].lower().replace("-", "")
    assert recover(phone, "nina@example.com", typed, LATEST).status_code == 200
    assert seen() == ["nina_bio", None, "omar"]
    assert sign_in(NEW) == (422, "sign_in_wrong")
    assert sign_in(LATEST) == (200, None)


def test_ac3_every_refusal_looks_the_same_and_attempts_are_limited(
    browser, join, database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A single minute for the whole test: the counts start again with each one.
    moment = datetime.now(UTC)
    monkeypatch.setattr(auth, "now", lambda: moment)
    done = record_fingerprints(monkeypatch)
    nobody = recover(browser(), "personne", "ABCD-EFGH-JKMN-PQRS", LATEST)
    assert told(nobody) == CODE_WRONG
    expected = everything(nobody)

    used = sign_up(browser())
    assert len(set(used)) == 8
    opened = recover(browser(), "nina_bio", used[0])
    assert (opened.status_code, len(opened.json()["recovery_codes"])) == (200, 8)
    right = opened.json()["recovery_codes"][0]
    join("sam_google")
    of_omar = sign_up(browser(), OMAR)
    take_codes_away(Database(database_url), "omar")
    # Kept under another secret: unreadable for the others.
    of_lou = sign_up(browser(session_secret="t" * 40), LOU)
    of_zoe = sign_up(browser(), ZOE)

    answers, work = {}, {}
    for case, identifier, code in (
        ("nobody", "personne", right),
        ("no password", "sam_google", right),
        ("no codes", "omar", of_omar[0]),
        ("unreadable codes", "lou", of_lou[0]),
        ("wrong code", "nina_bio", "ABCD-EFGH-JKMN-PQRS"),
        ("not a code", "nina_bio", "é" * 16),
        ("code of someone else", "nina_bio", of_zoe[0]),
        ("used code", "nina_bio", used[0]),
    ):
        done.clear()
        answer = recover(browser(), identifier, code, LATEST)
        answers[case] = everything(answer)
        work[case] = list(done)
    assert answers == dict.fromkeys(answers, expected)
    # As long to answer: the duration would tell which accounts exist.
    assert work == dict.fromkeys(answers, ONE_FINGERPRINT)
    # A good code, for her own account only.
    assert recover(browser(), "zoe", of_zoe[0]).status_code == 200

    limited = browser(recovery_rate_limit_address=3, client_ip_header="x-real-ip")
    blocked = []
    for address, identifier in (("203.0.113.7", "nina_bio"), ("203.0.113.8", "personne")):
        for _ in range(3):
            refused = recover(limited, identifier, used[0], headers={"x-real-ip": address})
            assert told(refused) == CODE_WRONG, identifier
        # Even with the right code.
        answer = recover(limited, identifier, right, headers={"x-real-ip": address})
        assert told(answer) == (429, {"detail": "too_many_requests"}), identifier
        blocked.append(everything(answer))
    assert blocked[0] == blocked[1]
    # It was the right one, and no refusal has spent it.
    elsewhere = recover(limited, "nina_bio", right, headers={"x-real-ip": "203.0.113.9"})
    assert elsewhere.status_code == 200


def test_ac4_the_codes_are_only_shown_after_the_right_password(browser) -> None:
    nina, omar, nobody, guest = browser(), browser(), browser(), browser()
    codes, of_omar = sign_up(nina), sign_up(omar, OMAR)
    assert guest.post("/api/decks", json={"name": "Bio"}).status_code == 201
    right, wrong = {"current_password": PASSWORD}, {"current_password": NEW}

    # To see them, then to get new ones.
    for method in ("POST", "PUT"):
        refused = [
            nina.request(method, CODES, json=wrong),
            nina.request(method, CODES, json={}),
            nobody.request(method, CODES, json=right),
            guest.request(method, CODES, json=right),
        ]
        # The whole answers: there is no code in them.
        assert [told(answer) for answer in refused] == [
            (422, {"detail": "current_password_wrong"}),
            (422, {"detail": "invalid_request"}),
            (401, {"detail": "account_required"}),
            (401, {"detail": "account_required"}),
        ], method
    assert nina.get(CODES).status_code == 405

    # Nothing changed, and the same password only shows one's own.
    assert (len(set(codes)), len(set(of_omar))) == (8, 8)
    for client, expected in ((nina, codes), (omar, of_omar)):
        seen = client.post(CODES, json=right)
        assert told(seen) == (200, {"state": "ready", "recovery_codes": expected})


def test_ac5_no_code_is_readable_anywhere_else(
    browser, database_url: str, caplog: pytest.LogCaptureFixture, capfd
) -> None:
    caplog.set_level(logging.DEBUG)
    # It has a level of its own, read when the database is opened.
    caplog.set_level(logging.DEBUG, logger="sqlalchemy")
    nina = browser()
    typed = {"current_password": PASSWORD}
    # The four answers that carry codes.
    signed_up = nina.post("/api/auth/sign-up", json=NINA)
    seen = nina.post(CODES, json=typed)
    renewed = nina.put(CODES, json=typed)
    first, second = signed_up.json()["recovery_codes"], renewed.json()["recovery_codes"]
    assert (len(set(first)), len(set(second))) == (8, 8)
    recovered = recover(nina, "nina_bio", second[0])
    third = recovered.json()["recovery_codes"]
    assert len({*first, *second, *third}) == 24

    accepted = [
        nina.get("/api/me"),
        browser().post("/api/auth/sign-in", json={"identifier": "nina_bio", "password": NEW}),
        nina.get("/api/me/export"),
    ]
    refused = [
        # Well formed, and refused by a rule.
        recover(browser(), "nina_bio", first[0]),
        recover(browser(), "nina_bio", third[0], "court"),
        # Malformed: a field too few, a code that is not a text, one far too long.
        browser().post("/api/auth/recovery", json={"recovery_code": third[0]}),
        recover(browser(), "nina_bio", [third[0]]),
        recover(browser(), "nina_bio", " ".join(third)),
    ]
    assert [answer.status_code for answer in accepted] == [200] * 3
    assert [(answer.status_code, answer.json()["detail"]) for answer in refused] == [
        (422, "recovery_wrong"),
        (422, "password_too_short"),
        *[(422, "invalid_request")] * 3,
    ]
    assert accepted[2].json()["account"]["pseudonym"] == "nina_bio"

    kept = read_all(Database(database_url))
    assert len(kept["recovery_codes"]) == 1
    printed = capfd.readouterr()
    # The requests to the database are in the logs, without what they carry.
    assert "recovery_codes" in caplog.text
    outside = [str(kept), caplog.text, printed.out, printed.err]
    outside += [f"{answer.headers} {answer.text}" for answer in accepted + refused]
    outside += [str(answer.headers) for answer in (signed_up, seen, renewed, recovered)]
    for code in (*first, *second, *third):
        for written in (code, code.replace("-", "")):
            assert [words for words in outside if written in words] == []
