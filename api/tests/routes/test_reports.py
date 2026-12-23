# Made up for this test.
CODE = "an-install-code-for-the-tests-only"


def test_reports_and_moderation(join) -> None:
    """CA-50, CA-51, CA-97, CA-98 through the API: the creator never sees who nor what."""
    alice, sam, admin = join("alice"), join("sam"), join("admin", install_code=CODE)
    asked = {"pseudonym": "admin", "install_code": CODE}
    assert admin.post("/api/me/administrator", json=asked).status_code == 204
    assert admin.get("/api/me").json()["profile"]["admin"] is True
    assert alice.get("/api/me").json()["profile"]["admin"] is False
    # Before they delete their account: nobody else would deal with the reports.
    assert admin.get("/api/me/deletion").json()["last_admin"] is True
    assert alice.get("/api/me/deletion").json()["last_admin"] is False
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    alice.put(f"/api/decks/{deck}/publication", json={})
    sent = sam.post(
        f"/api/decks/{deck}/reports", json={"category": "copyright", "text": "Copie d'un manuel"}
    )
    assert sent.status_code == 201
    report = sent.json()["id"]
    for refused in (
        alice.get("/api/moderation/reports"),
        sam.get("/api/moderation/removals"),
        alice.post(f"/api/moderation/decks/{deck}/removal", json={"reason": "x"}),
        sam.put(f"/api/moderation/reports/{report}/state", json={"state": "done"}),
    ):
        assert refused.status_code == 403
    assert alice.post(f"/api/reports/{report}/comments", json={"text": "?"}).status_code == 404
    (seen,) = admin.get("/api/moderation/reports").json()
    assert (seen["reporter"], seen["text"]) == ("sam", "Copie d'un manuel")
    assert sam.get("/api/me/reports").json()[0]["reporter"] is None
    removed = admin.post(f"/api/moderation/decks/{deck}/removal", json={"reason": "Droit d'auteur"})
    assert removed.status_code == 204
    removal = alice.get(f"/api/decks/{deck}/removal").json()["removal"]
    assert removal["reason"] == "Droit d'auteur"
    everything = str(alice.get("/api/notifications").json()) + str(removal)
    assert "sam" not in everything and "manuel" not in everything
    assert alice.put(f"/api/decks/{deck}/publication", json={}).status_code == 422
    contest = f"/api/decks/{deck}/removal/contest"
    assert alice.post(contest, json={"text": "C'est un cours"}).status_code == 204
    assert alice.post(contest, json={"text": "Encore"}).status_code == 409
    assert admin.put(f"/api/moderation/decks/{deck}/republish").status_code == 204
    assert alice.put(f"/api/decks/{deck}/publication", json={}).status_code == 204
