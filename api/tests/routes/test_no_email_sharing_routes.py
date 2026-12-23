"""s50: sharing and inviting with an address, through the API: refused without Google, as before
with the fake one (D-163)."""

from httpx import Response

PASSWORD = "quatre-chevaux-verts-42"  # noqa: S105 - made up for these tests


def told(answer: Response) -> tuple[int, object]:
    return answer.status_code, answer.json() if answer.content else None


def test_ac3_every_address_gets_the_same_answer(make_client, join) -> None:
    def sign_up(pseudonym: str):
        """A browser on the instance without Google."""
        browser = make_client(auth_mode="password")
        address = f"{pseudonym}@example.com"
        typed = {"age_declared": True, "pseudonym": pseudonym, "email": address}
        signed_up = browser.post("/api/auth/sign-up", json=typed | {"password": PASSWORD})
        assert signed_up.is_success
        return browser

    # On the same database, from when the instance used the fake Google.
    join("omar")
    sign_up("nina")
    lea = sign_up("lea")
    addresses = {
        "an account of Google": "omar@example.com",
        "an account with a password": "nina@example.com",
        "nobody": "ghost@example.com",
        "mine": "lea@example.com",
    }
    deck = lea.post("/api/decks", json={"name": "Biologie"}).json()["id"]
    group = lea.post("/api/groups", json={"name": "Classe", "invitees": ""}).json()["id"]

    def answers(path: str, field: str, **more: str) -> dict[str, Response]:
        return {
            whose: lea.post(path, json={field: address} | more)
            for whose, address in addresses.items()
        }

    def same_for_all(answer: object) -> dict[str, object]:
        return dict.fromkeys(addresses, answer)

    shared = answers(f"/api/accesses/deck/{deck}", "to", right="read")
    refused = (422, {"detail": "share_needs_pseudonym"})
    assert {whose: told(answer) for whose, answer in shared.items()} == same_for_all(refused)
    # Down to the headers and to each byte.
    whole = {
        (one.status_code, one.content, *sorted(one.headers.items())) for one in shared.values()
    }
    assert len(whole) == 1

    previews = answers("/api/groups/invitees/preview", "invitees")
    assert {whose: told(answer) for whose, answer in previews.items()} == {
        # The line repeats what was typed, and nothing else changes.
        whose: (200, {"lines": [{"text": address, "line": "unknown"}], "to_invite": 0})
        for whose, address in addresses.items()
    }

    invited = answers(f"/api/groups/{group}/invitations", "invitees")
    nobody = (200, {"sent": 0})
    assert {whose: told(answer) for whose, answer in invited.items()} == same_for_all(nobody)


def test_ac5_the_fake_google_still_shares_with_an_address(join) -> None:
    alice, address = join("alice"), "nina@example.com"
    deck = alice.post("/api/decks", json={"name": "Biologie"}).json()["id"]
    given = alice.post(f"/api/accesses/deck/{deck}", json={"to": address, "right": "read"})
    assert told(given) == (204, None)
    listed = {"invitees": address}
    assert told(alice.post("/api/groups/invitees/preview", json=listed)) == (
        200,
        {"lines": [{"text": address, "line": "address"}], "to_invite": 1},
    )
    created = alice.post("/api/groups", json={"name": "Classe"} | listed)
    assert created.status_code == 201

    # Nobody had this address until now.
    nina = join("nina")
    opened = nina.get(f"/api/decks/{deck}")
    assert (opened.status_code, opened.json().get("right")) == (200, "read")
    waiting = nina.get("/api/group-invitations").json()
    assert [one["group_id"] for one in waiting] == [created.json()["id"]]

    # Last, so that all the above is seen to hold: the site offers what the API accepts.
    assert alice.get("/api/instance").json().get("share_by_address") is True
