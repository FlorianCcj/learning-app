def test_handing_over_a_deck(join) -> None:
    """CA-38 through the API."""
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    shared = alice.post(f"/api/accesses/deck/{deck}", json={"to": "sam", "right": "own"})
    assert shared.status_code == 204
    assert sam.put(f"/api/transfers/deck/{deck}", json={"to": "sam"}).status_code == 403
    assert alice.put(f"/api/transfers/deck/{deck}", json={"to": "sam"}).status_code == 204
    state = alice.get(f"/api/transfers/deck/{deck}").json()["transfer"]
    assert state["candidate"] == "sam"
    (offered,) = sam.get("/api/me/transfers").json()
    assert (
        alice.post(f"/api/transfers/{offered['id']}/answer", json={"accept": True}).status_code
        == 404
    )
    assert (
        sam.post(f"/api/transfers/{offered['id']}/answer", json={"accept": True}).status_code == 204
    )
    assert sam.get(f"/api/decks/{deck}").json()["creator"] is None
    assert alice.get(f"/api/decks/{deck}").json()["right"] == "own"
