"""s48: what the acceptance tests of `test_recovery_routes.py`, which are frozen, do not cover."""

from fastapi.testclient import TestClient
from tests.routes.test_password_routes import NINA, PASSWORD
from tests.routes.test_recovery_routes import CODE_WRONG, CODES, NEW, recover, sign_up, told

UNKNOWN_CODE = "ABCD-EFGH-JKMN-PQRS"
SIGN_IN = {"identifier": "nina_bio", "password": PASSWORD}
TOO_MANY = (429, {"detail": "too_many_requests"})


def test_a_code_signs_in_to_an_account_being_deleted_and_nothing_more(client: TestClient) -> None:
    """As a password does: only to see it, and cancel (D-80)."""
    codes = sign_up(client)
    asked = client.put("/api/me/deletion", json={"designated": {}})
    assert asked.status_code == 200

    assert recover(client, "nina_bio", codes[0]).status_code == 200
    assert client.get("/api/me").json()["profile"]["erase_at"] == asked.json()["erase_at"]
    closed = (403, {"detail": "account_being_deleted"})
    typed = {"current_password": NEW}
    for answer in (
        client.get("/api/decks"),
        client.post(CODES, json=typed),
        client.put(CODES, json=typed),
    ):
        assert told(answer) == closed
    assert client.delete("/api/me/deletion").status_code == 204
    assert client.post(CODES, json=typed).status_code == 200


def test_codes_and_sign_ins_are_counted_apart(make_client) -> None:
    """Failed sign-ins from a whole school do not close the codes, nor the other way round."""
    limits = {"sign_in_rate_limit_address": 2, "recovery_rate_limit_address": 1}
    client = make_client(client_ip_header="x-real-ip", **limits)
    school, home = {"x-real-ip": "203.0.113.7"}, {"x-real-ip": "203.0.113.8"}
    assert client.post("/api/auth/sign-up", json=NINA, headers=school).status_code == 201

    # To see one's codes counts with the sign-ins, and to ask for others too.
    typed = {"current_password": PASSWORD}
    assert client.post(CODES, json=typed, headers=school).status_code == 200
    assert told(client.put(CODES, json=typed, headers=school)) == TOO_MANY
    assert told(client.post(CODES, json=typed, headers=school)) == TOO_MANY
    assert told(client.post("/api/auth/sign-in", json=SIGN_IN, headers=school)) == TOO_MANY
    assert told(recover(client, "nina_bio", UNKNOWN_CODE, headers=school)) == CODE_WRONG

    assert told(recover(client, "nina_bio", UNKNOWN_CODE, headers=home)) == CODE_WRONG
    refused = recover(client, "nina_bio", UNKNOWN_CODE, headers=home)
    assert (told(refused), refused.headers["retry-after"]) == (TOO_MANY, "60")
    assert client.post("/api/auth/sign-in", json=SIGN_IN, headers=home).status_code == 200


def test_every_text_sent_with_a_code_has_a_greatest_size(client: TestClient) -> None:
    """Refused by the model, before anything reads it."""
    code = sign_up(client)[0]
    right = {"identifier": "nina_bio", "recovery_code": code, "new_password": NEW}
    refused = (422, {"detail": "invalid_request"})

    too_long = {
        "identifier": "a" * 255,
        # The right one, but for the spaces.
        "recovery_code": code.ljust(101),
        "new_password": "a" * 1025,
        "destination": "/".ljust(2001, "a"),
    }
    for field, typed in too_long.items():
        answer = client.post("/api/auth/recovery", json=right | {field: typed})
        assert told(answer) == refused, field
    for method in ("POST", "PUT"):
        answer = client.request(method, CODES, json={"current_password": "a" * 1025})
        assert told(answer) == refused, method

    # Up to there, each one is read. The page to find again is on this site.
    longest = {"recovery_code": code.ljust(100), "destination": "/".ljust(2000, "a")}
    answer = client.post("/api/auth/recovery", json=right | longest)
    assert (answer.status_code, answer.json()["destination"]) == (200, longest["destination"])


def test_an_answer_with_codes_is_kept_nowhere(client: TestClient) -> None:
    typed = {"current_password": PASSWORD}
    signed_up = client.post("/api/auth/sign-up", json=NINA)
    seen = client.post(CODES, json=typed)
    renewed = client.put(CODES, json=typed)
    recovered = recover(client, "nina_bio", renewed.json()["recovery_codes"][0])

    answers = (signed_up, seen, renewed, recovered)
    assert [len(answer.json()["recovery_codes"]) for answer in answers] == [8] * 4
    assert [answer.headers.get("cache-control") for answer in answers] == ["no-store"] * 4
