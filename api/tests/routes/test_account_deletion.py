def test_an_account_being_deleted_can_only_cancel(join, make_client) -> None:
    """CA-55 through the API (D-80): signed out at once, turned off until it cancels."""
    alice = join("alice")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    seen = alice.get("/api/me/deletion").json()
    assert seen["erase_at"] is None
    assert [o["name"] for o in seen["objects"]] == ["Analyse"]
    asked = alice.put("/api/me/deletion", json={"designated": {}})
    assert asked.status_code == 200
    assert alice.get("/api/me").json()["kind"] == "nobody"
    again = make_client()
    again.post("/api/auth/mock", json={"email": "alice@example.com"})
    me = again.get("/api/me").json()
    assert me["profile"]["erase_at"] == asked.json()["erase_at"]
    refused = again.get(f"/api/decks/{deck}")
    assert (refused.status_code, refused.json()["detail"]) == (403, "account_being_deleted")
    assert again.delete("/api/me/deletion").status_code == 204
    assert again.get(f"/api/decks/{deck}").status_code == 200
    assert again.delete("/api/me/deletion").status_code == 404
