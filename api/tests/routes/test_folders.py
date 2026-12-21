def test_share_file_and_stop(join) -> None:
    alice, sam = join("alice"), join("sam")
    deck = alice.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    alice.put(f"/api/decks/{deck}/labels", json={"names": ["Maths"]})
    (tag,) = alice.get("/api/labels").json()
    label, page = tag["id"], f"/api/labels/{tag['id']}"
    for refused in (sam.get(page), sam.put(page, json={"name": "x"}), sam.delete(page)):
        assert (refused.status_code, refused.json()["detail"]) == (404, "label_not_found")
    given = {"to": "sam", "right": "read"}
    assert alice.post(f"/api/accesses/label/{label}", json=given).status_code == 204

    (folder,) = sam.get("/api/folders").json()
    assert (folder["name"], folder["creator"], folder["right"]) == ("Maths", "alice", "read")
    content = sam.get(page)
    assert [found["name"] for found in content.json()["decks"]] == ["Analyse"]
    assert "example.com" not in content.text
    assert sam.get(f"/api/decks/{deck}/labels").json()["folders"][0]["id"] == label
    mine = sam.post("/api/decks", json={"name": "Probas"}).json()["id"]
    for refused in (
        sam.put(f"{page}/decks/{mine}"),
        sam.delete(f"{page}/decks/{deck}"),
        sam.delete(f"{page}/sharing"),
        sam.put(page, json={"name": "x"}),
        sam.delete(page),
        sam.get(f"/api/accesses/label/{label}"),
        sam.post(f"/api/accesses/label/{label}", json={"to": "alice", "right": "read"}),
    ):
        assert (refused.status_code, refused.json()["detail"]) == (403, "right_too_low")

    card = alice.post(f"/api/decks/{deck}/cards", json={"front": "Q", "back": "R"}).json()["id"]
    assert alice.put(f"{page}/cards/{card}").status_code == 204
    assert sam.get(page).json()["cards"][0]["can_manage"] is False
    assert alice.delete(f"{page}/cards/{card}").status_code == 204
    assert alice.delete(f"{page}/decks/{deck}").status_code == 204
    assert sam.get(f"/api/decks/{deck}").status_code == 404
    assert alice.put(f"{page}/decks/{deck}").status_code == 204
    assert alice.delete(f"{page}/sharing").status_code == 204
    assert sam.get(page).status_code == 404
