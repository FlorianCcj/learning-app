from tests.routes.test_cards import CLOZE, new_card


def test_a_card_alone_then_a_copy(join) -> None:
    alice, sam = join("alice"), join("sam")
    deck, card = new_card(alice, CLOZE)
    given = {"to": "sam", "right": "read"}
    assert alice.post(f"/api/accesses/card/{card['id']}", json=given).status_code == 204

    found = sam.get("/api/shared-cards").json()
    assert [shown["id"] for shown in found["cards"]] == [card["id"]]
    assert found["creators"] == {card["id"]: "alice"}
    assert sam.put("/api/shared-cards/review").status_code == 204
    opened = sam.get("/api/shared-cards/review?mode=learn")
    assert [shown["deck_name"] for shown in opened.json()["cards"]] == [None, None]
    assert sam.get("/api/review/decks").json()["decks"][0]["id"] is None
    assert "Biologie" not in opened.text + sam.get(f"/api/cards/{card['id']}").text
    assert sam.delete("/api/shared-cards/review").status_code == 204
    for url in (f"/api/decks/{deck}", f"/api/decks/{deck}/cards", f"/api/decks/{deck}/review"):
        assert sam.get(url).status_code == 404
    assert sam.post(f"/api/decks/{deck}/copy").status_code == 404

    copied = sam.post(f"/api/cards/{card['id']}/copy", json={"deck_name": "Le mien"})
    assert copied.status_code == 201
    mine = sam.get(f"/api/decks/{copied.json()['deck_id']}").json()
    assert (mine["name"], mine["card_count"]) == ("Le mien", 1)
    again = alice.post(f"/api/decks/{deck}/copy").json()["id"]
    assert alice.get(f"/api/decks/{again}").json()["copied_from"] == "Biologie"
