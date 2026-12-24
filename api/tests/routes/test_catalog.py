def test_the_catalog(join, client) -> None:
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    refused = sam.put(f"/api/decks/{deck}/publication", json={})
    assert refused.status_code == 404
    published = alice.put(
        f"/api/decks/{deck}/publication", json={"public_tags": ["Maths"], "language": "fr"}
    )
    assert published.status_code == 204
    (found,) = sam.get("/api/catalog", params={"tags": ["maths"]}).json()
    assert (found["name"], found["public_tags"], found["creator"]) == (
        "Analyse",
        ["Maths"],
        "alice",
    )
    assert sam.get(f"/api/decks/{deck}").json()["right"] == "read"
    assert sam.get(f"/api/decks/{deck}/publication").json()["public"] is True
    assert sam.get("/api/catalog/tags", params={"text": "ma"}).json()[0]["deck_count"] == 1
    guest = client.get("/api/catalog")
    assert guest.status_code == 401
    assert (
        alice.delete(f"/api/decks/{deck}/publication", params={"later": False}).status_code == 204
    )
    assert sam.get("/api/catalog").json() == []
    assert sam.get(f"/api/decks/{deck}").status_code == 404
