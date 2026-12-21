def test_a_link_from_creation_to_revocation(join, client) -> None:
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    path = f"/api/accesses/deck/{deck}/links"
    body = {"max_uses": 2, "days": 30}
    alice.post(f"/api/accesses/deck/{deck}", json={"to": "sam", "right": "edit"})
    for refused in (sam.post(path, json=body), sam.get(path)):
        assert (refused.status_code, refused.json()["detail"]) == (403, "right_too_low")
    created = alice.post(path, json=body).json()

    someone = client
    opened = someone.post("/api/reading-links/open", json={"token": created["token"]})
    assert opened.json() == {"kind": "deck", "id": deck}
    assert someone.get(f"/api/decks/{deck}").json()["right"] == "read"
    refused = someone.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"})
    assert refused.status_code == 403
    (link,) = alice.get(path).json()
    assert (link["use_count"], link["max_uses"]) == (1, 2)
    assert created["token"] not in alice.get(path).text

    assert sam.delete(f"/api/reading-links/{link['id']}").status_code == 403
    assert alice.delete(f"/api/reading-links/{link['id']}").status_code == 204
    assert someone.get(f"/api/decks/{deck}").status_code == 404
    gone = someone.post("/api/reading-links/open", json={"token": created["token"]})
    assert (gone.status_code, gone.json()["detail"]) == (404, "reading_link_not_found")
