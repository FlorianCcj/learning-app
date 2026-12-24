def test_entering_a_group_with_a_code(join) -> None:
    alice, lea, eve = join("alice"), join("lea"), join("eve")
    group = alice.post("/api/groups", json={"name": "Classe"}).json()["id"]
    link = alice.post(f"/api/groups/{group}/links", json={"days": 7, "needs_approval": True})
    assert link.status_code == 201
    code = link.json()["code"]
    refused = lea.post(f"/api/groups/{group}/links", json={"days": 7})
    assert refused.status_code == 404
    seen = lea.post("/api/group-links/look-up", json={"code": code}).json()
    assert (seen["group_name"], seen["entry"]) == ("Classe", None)
    missing = lea.post("/api/group-links/join", json={"code": code})
    assert (missing.status_code, missing.json()["detail"]) == (422, "show_name_missing")
    asked = lea.post("/api/group-links/join", json={"code": code, "show_name": False})
    assert asked.json()["entry"] == "waiting"
    (request,) = alice.get(f"/api/groups/{group}/links").json()["requests"]
    assert (
        eve.post(
            "/api/join-requests/answer", json={"ids": [request["id"]], "accept": True}
        ).status_code
        == 404
    )
    assert (
        alice.post(
            "/api/join-requests/answer", json={"ids": [request["id"]], "accept": True}
        ).status_code
        == 204
    )
    assert lea.get(f"/api/groups/{group}").json()["role"] == "member"
    unknown = eve.post("/api/group-links/look-up", json={"code": "ABCD-EFGH"})
    assert (unknown.status_code, unknown.json()["detail"]) == (404, "group_code_not_valid")
    assert "Classe" not in unknown.text
