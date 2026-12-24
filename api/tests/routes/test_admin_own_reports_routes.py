"""s52: D-73 does not change for a creator who is not an administrator, through the API."""

from uuid import uuid4

from fastapi.testclient import TestClient
from httpx import Response

# Made up for this test.
CODE = "an-install-code-for-the-tests-only"
# Of the person who reports. None of these can be found anywhere by chance.
ADDRESS = "kestrel.marsh@example.com"
WHO = "zephyrine_quill"
TEXT = "Recopié du manuel Tournebroche"
COMMENT = "Voir la page des brimborions"
REPLY = "Nous comparons avec le grimoire"
REASON = "Droit d'auteur"

TOO_LOW = (403, {"detail": "right_too_low"})
NOT_FOUND = (404, {"detail": "report_not_found"})
MODERATION = ("/api/moderation/reports?open_only=false", "/api/moderation/removals")


def told(answer: Response) -> tuple[int, object]:
    return answer.status_code, answer.json() if answer.content else None


def done(answer: Response) -> None:
    assert answer.status_code == 204


def test_ac4_neither_the_creator_nor_a_former_one_learns_who_reported_nor_what(join) -> None:
    creator, former = join("alice"), join("hugo")
    reporter, admin = join("kestrel.marsh"), join("admin", install_code=CODE)
    done(reporter.put("/api/me/profile", json={"pseudonym": WHO}))
    typed = {"pseudonym": "admin", "install_code": CODE}
    done(admin.post("/api/me/administrator", json=typed))

    deck = former.post("/api/decks", json={"name": "Analyse"}).json()["id"]
    done(former.put(f"/api/decks/{deck}/publication", json={}))
    sent = reporter.post(f"/api/decks/{deck}/reports", json={"category": "other", "text": TEXT})
    comments = f"/api/reports/{sent.json()['id']}/comments"
    done(reporter.post(comments, json={"text": COMMENT}))
    done(former.put(f"/api/transfers/deck/{deck}", json={"to": "alice"}))
    (offered,) = creator.get("/api/me/transfers").json()
    done(creator.post(f"/api/transfers/{offered['id']}/answer", json={"accept": True}))
    # The administrator is accepted on this very report: only the role is missing to the others.
    done(admin.post(comments, json={"text": REPLY}))

    def learns_nothing(person: TestClient) -> None:
        assert [told(person.get(page)) for page in MODERATION] == [TOO_LOW, TOO_LOW]
        # The same answer for a report that does not exist.
        invented = f"/api/reports/{uuid4()}/comments"
        answers = [told(person.post(path, json={"text": "Qui ?"})) for path in (comments, invented)]
        assert answers == [NOT_FOUND, NOT_FOUND]
        assert told(person.get("/api/me/reports")) == (200, [])
        pages = {
            page: person.get(page)
            for page in (
                "/api/notifications",
                f"/api/decks/{deck}",
                f"/api/decks/{deck}/removal",
                "/api/me/export",
            )
        }
        # Each one is open to them: what is not found there was not shown.
        assert {page: read.status_code for page, read in pages.items()} == dict.fromkeys(pages, 200)
        found = {
            (page, hidden)
            for page, read in pages.items()
            for hidden in (WHO, ADDRESS, TEXT, COMMENT, REPLY)
            if hidden in read.text
        }
        assert found == set()

    def others_read_it_all() -> None:
        """At the same moment, so that there is something to hide."""
        seen = admin.get(MODERATION[0]).text
        assert [part for part in (WHO, TEXT, COMMENT, REPLY) if part not in seen] == []
        # The administrator does not see the address either: only its owner does.
        mine = reporter.get("/api/me/export").text
        assert [part for part in (WHO, ADDRESS, TEXT, COMMENT, REPLY) if part not in mine] == []

    def reason_given_to(person: TestClient) -> str | None:
        removal = person.get(f"/api/decks/{deck}/removal").json()["removal"]
        return removal and removal["reason"]

    people = {"creator": creator, "former creator": former}
    for person in people.values():
        learns_nothing(person)
    others_read_it_all()
    assert {who: reason_given_to(person) for who, person in people.items()} == dict.fromkeys(people)

    done(admin.post(f"/api/moderation/decks/{deck}/removal", json={"reason": REASON}))
    for person in people.values():
        learns_nothing(person)
    others_read_it_all()
    assert {who: reason_given_to(person) for who, person in people.items()} == dict.fromkeys(
        people, REASON
    )
    kinds = [news["kind"] for news in creator.get("/api/notifications").json()]
    assert "catalog_removed" in kinds
