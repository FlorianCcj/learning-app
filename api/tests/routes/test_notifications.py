from tests.routes.test_cards import CLOZE, new_card


def test_bell_history_settings_and_errors(join) -> None:
    alice, sam = join("alice"), join("sam")
    deck, card = new_card(alice, CLOZE)
    given = {"to": "sam", "right": "read"}
    assert alice.post(f"/api/accesses/deck/{deck}", json=given).status_code == 204
    assert sam.get("/api/me").json()["profile"]["unread_notifications"] == 1
    (shown,) = sam.get("/api/notifications?unread=true&type=share").json()
    assert (shown["kind"], shown["actor"], shown["target"]) == (
        "share_received",
        "alice",
        {"kind": "deck", "id": deck},
    )
    assert sam.post(f"/api/notifications/{shown['id']}/read").status_code == 204
    assert sam.get("/api/notifications?unread=true").json() == []
    assert len(sam.get("/api/notifications").json()) == 1

    url = f"/api/cards/{card['id']}/errors"
    assert sam.post(url, json={"message": "faux"}).status_code == 204
    (error,) = alice.get("/api/notifications").json()
    page = f"/api/card-errors/{error['target']['id']}"
    found = alice.get(page)
    assert (found.json()["message"], found.json()["author"]) == ("faux", "sam")
    assert "example.com" not in found.text
    assert sam.get(page).status_code == 403
    assert sam.post(f"{page}/close", json={"fixed": True}).status_code == 403
    assert alice.post(f"{page}/close", json={"fixed": False}).status_code == 204
    assert sam.get("/api/notifications").json()[0]["kind"] == "card_error_closed"
    assert alice.post("/api/notifications/read").status_code == 204

    settings = "/api/notifications/settings"
    assert sam.put(f"{settings}/share", json={"enabled": False}).status_code == 204
    changed = {one["type"]: one["enabled"] for one in sam.get(settings).json()}
    assert (changed["share"], changed["transfer"]) == (False, True)
    refused = sam.put(f"{settings}/transfer", json={"enabled": False})
    assert (refused.status_code, refused.json()["detail"]) == (422, "notification_imposed")


def test_without_an_account(client) -> None:
    for answer in (
        client.get("/api/notifications"),
        client.post("/api/notifications/read"),
        client.get("/api/notifications/settings"),
    ):
        assert (answer.status_code, answer.json()["detail"]) == (401, "account_required")
