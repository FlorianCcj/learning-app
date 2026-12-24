from tests.routes.test_cards import CLOZE, new_card


def test_delete_later_cancel_then_delete_now(join) -> None:
    alice, sam = join("alice"), join("sam")
    deck, _ = new_card(alice, CLOZE)
    page, deletion = f"/api/decks/{deck}", f"/api/decks/{deck}/deletion"
    given = {"to": "sam", "right": "edit"}
    assert alice.post(f"/api/accesses/deck/{deck}", json=given).status_code == 204
    assert sam.post(f"{page}/cards", json={"front": "Q", "back": "R"}).status_code == 201
    asked = alice.get(deletion).json()
    assert asked == {"card_count": 2, "persons": 1, "contributors": {"sam": 1}, "days": 30}
    for refused in (sam.get(deletion), sam.put(deletion), sam.delete(deletion), sam.delete(page)):
        assert refused.status_code == 403

    assert alice.put(deletion).status_code == 204
    assert sam.get(page).json()["erased_in_days"] == 30
    assert [one["id"] for one in alice.get("/api/decks/trash").json()] == [deck]
    assert alice.delete(deletion).status_code == 204
    assert sam.get(page).json()["erased_in_days"] is None

    assert alice.delete(page).status_code == 204
    assert sam.get(page).status_code == 404
    (kept,) = sam.get("/api/decks/trash").json()
    assert (kept["kept"], kept["card_count"]) == (True, 1)
