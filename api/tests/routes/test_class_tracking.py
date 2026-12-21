def test_class_tracking(join) -> None:
    alice, lea = join("alice"), join("lea")
    group = alice.post("/api/groups", json={"name": "Classe", "invitees": "lea"}).json()["id"]
    (invitation,) = lea.get("/api/group-invitations").json()
    lea.post(
        f"/api/group-invitations/{invitation['id']}/answer",
        json={"accept": True, "show_name": False},
    )
    assert alice.get(f"/api/groups/{group}/tracking").status_code == 403
    teaching = lea.put(f"/api/groups/{group}/teaching", json={"value": True})
    assert (teaching.status_code, teaching.json()["detail"]) == (403, "right_too_low")
    assert alice.put(f"/api/groups/{group}/teaching", json={"value": True}).status_code == 204
    assert lea.get(f"/api/groups/{group}").json()["tracked_by"] == ["alice"]
    tracking = alice.get(f"/api/groups/{group}/tracking", params={"text": "le"})
    (line,) = tracking.json()["students"]
    assert (line["pseudonym"], line["sharing"]) == ("lea", True)
    weeks = alice.get(f"/api/groups/{group}/tracking/{line['membership_id']}/weeks")
    assert weeks.status_code == 200
    assert "grade" not in tracking.text + weeks.text
    assert lea.get(f"/api/groups/{group}/tracking").status_code == 403
    assert lea.get(f"/api/groups/{group}/tracking/me").json()["line"]["pseudonym"] == "lea"
    stop = lea.put(f"/api/groups/{group}/progress-sharing", json={"value": False})
    assert stop.status_code == 204
    hidden = alice.get(f"/api/groups/{group}/tracking/{line['membership_id']}/weeks")
    assert (hidden.status_code, hidden.json()["detail"]) == (404, "progress_not_shared")
