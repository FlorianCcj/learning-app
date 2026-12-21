def test_a_group_from_creation_to_moderation(join, client) -> None:
    alice, sam, lea = join("alice"), join("sam"), join("lea")
    preview = alice.post("/api/groups/invitees/preview", json={"invitees": "sam\nx@example.com\n?"})
    assert [line["line"] for line in preview.json()["lines"]] == ["pseudonym", "address", "unknown"]
    created = alice.post("/api/groups", json={"name": "élève-2nde", "invitees": "sam\nlea"})
    assert created.status_code == 201
    group = created.json()["id"]
    page = f"/api/groups/{group}"

    (invitation,) = sam.get("/api/group-invitations").json()
    assert invitation["group_name"] == "élève-2nde"
    answer = f"/api/group-invitations/{invitation['id']}/answer"
    refused = sam.post(answer, json={"accept": True})
    assert (refused.status_code, refused.json()["detail"]) == (422, "show_name_missing")
    assert sam.post(answer, json={"accept": True, "show_name": False}).status_code == 204
    (lea_invitation,) = lea.get("/api/group-invitations").json()
    lea.post(f"/api/group-invitations/{lea_invitation['id']}/answer", json={"accept": True, "show_name": True})

    seen = sam.get(page).json()
    assert (seen["role"], seen["members"], seen["invitations"]) == ("member", [], [])
    for refused in (
        sam.post(f"{page}/invitations", json={"invitees": "x@example.com"}),
        sam.delete(page),
        sam.put(page, json={"name": "x"}),
    ):
        assert (refused.status_code, refused.json()["detail"]) == (403, "right_too_low")
    assert client.get(page).status_code == 404
    assert join("eve").get(page).status_code == 404

    members = {m["pseudonym"]: m["id"] for m in alice.get(page).json()["members"]}
    assert sam.put(f"/api/memberships/{members['sam']}/moderator", json={"value": True}).status_code == 403
    assert alice.put(f"/api/memberships/{members['sam']}/moderator", json={"value": True}).status_code == 204
    assert sam.post(f"{page}/invitations", json={"invitees": "x@example.com"}).json() == {"sent": 1}
    assert sam.delete(f"/api/memberships/{members['lea']}").status_code == 204
    shown = alice.get(page)
    assert [m["pseudonym"] for m in shown.json()["members"]] == ["sam"]
    assert "x@example.com" not in shown.text
    assert "x@example.com" in sam.get(page).text
    assert "sam@example.com" not in shown.text
