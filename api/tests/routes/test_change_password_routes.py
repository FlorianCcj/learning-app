"""s47: changing one's password, through the API (D-159, D-160)."""

from tests.routes.test_password_routes import NINA, PASSWORD

NEW = "nuages-gris-du-matin"
OMAR = NINA | {"pseudonym": "omar", "email": "omar@example.com"}
CHANGE = {"current_password": PASSWORD, "new_password": NEW}


def test_ac2_the_other_devices_are_signed_out_and_this_one_stays(make_client) -> None:
    phone, laptop, omar = make_client(), make_client(), make_client()
    assert phone.post("/api/auth/sign-up", json=NINA).status_code == 201
    typed = {"identifier": "nina_bio", "password": PASSWORD}
    assert laptop.post("/api/auth/sign-in", json=typed).status_code == 200
    assert omar.post("/api/auth/sign-up", json=OMAR).status_code == 201

    def seen() -> list[tuple[str, str | None]]:
        answers = [browser.get("/api/me").json() for browser in (phone, laptop, omar)]
        return [(me["kind"], (me["profile"] or {}).get("pseudonym")) for me in answers]

    assert seen() == [("account", "nina_bio"), ("account", "nina_bio"), ("account", "omar")]
    changed = phone.put("/api/auth/password", json=CHANGE)
    assert (changed.status_code, changed.content) == (204, b"")
    assert seen() == [("account", "nina_bio"), ("nobody", None), ("account", "omar")]


def test_ac5_a_session_without_an_account_is_refused(make_client) -> None:
    nobody, guest = make_client(), make_client()
    assert guest.post("/api/decks", json={"name": "Bio"}).status_code == 201
    assert [browser.get("/api/me").json()["kind"] for browser in (nobody, guest)] == [
        "nobody",
        "guest",
    ]

    answers = [browser.put("/api/auth/password", json=CHANGE) for browser in (nobody, guest)]
    told = [(answer.status_code, answer.content) for answer in answers]
    assert told == [(401, b'{"detail":"account_required"}')] * 2
