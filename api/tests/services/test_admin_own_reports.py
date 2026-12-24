"""s52: an administrator deals with the reports on their own decks too (D-162), with the
database. Each test has one administrator only: nobody else could do it for them."""

from datetime import timedelta
from uuid import UUID

from tests.services.conftest import NOW, account, administrator
from tests.services.test_decks import new_deck
from tests.services.test_passwords import SIGNED_IN, outcome

from learning_app_api.services.catalog import list_catalog, publish
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.decks import read_deck
from learning_app_api.services.reports import (
    Category,
    Decision,
    State,
    allow_republish,
    comment,
    list_reports,
    my_reports,
    remove_deck,
    report_deck,
    set_state,
)
from learning_app_api.services.transfers import TargetKind, answer, my_offers, offer

# What `outcome` says when nothing is refused.
ACCEPTED = SIGNED_IN
NEEDS_CONSENT = (Refused, "republish_needs_admin", None)


def publishing(context: Context, creator: UUID, deck: UUID) -> tuple[object, ...]:
    return outcome(publish, context, creator, deck, public_tags=[], language=None, now=NOW)


def public_deck(context: Context, creator: UUID) -> UUID:
    deck = new_deck(context, creator, "Analyse")
    assert publishing(context, creator, deck) == ACCEPTED
    return deck


def moderation(context: Context, admin: UUID, *, open_only: bool = True) -> list[object]:
    """What the moderation shows: who, what they wrote, and the comments."""
    return [
        (seen.id, seen.reporter, seen.text, [(said.by_admin, said.text) for said in seen.comments])
        for seen in list_reports(context, admin, open_only=open_only)
    ]


def followed(context: Context, reporter: UUID) -> list[object]:
    """What the person who reported finds in their own reports."""
    return [
        (mine.state, mine.decision, [(said.by_admin, said.text) for said in mine.comments])
        for mine in my_reports(context, reporter)
    ]


def in_catalog(context: Context, reader: UUID) -> list[UUID]:
    return [deck.id for deck in list_catalog(context, reader)]


def test_ac1_an_administrator_handles_the_reports_on_a_deck_they_created(
    context: Context, sam: UUID
) -> None:
    admin = administrator(context, "admin")
    deck = public_deck(context, admin)
    report = report_deck(context, sam, deck, Category.COPYRIGHT, "Recopié d'un livre", now=NOW)
    comment(context, sam, report, "Au chapitre 3", now=NOW)
    asked, replied = (False, "Au chapitre 3"), (True, "Je vérifie")

    assert moderation(context, admin) == [(report, "sam_k", "Recopié d'un livre", [asked])]

    assert outcome(comment, context, admin, report, "Je vérifie", now=NOW) == ACCEPTED
    assert outcome(set_state, context, admin, report, State.IN_PROGRESS, now=NOW) == ACCEPTED
    assert followed(context, sam) == [(State.IN_PROGRESS, None, [asked, replied])]
    assert outcome(set_state, context, admin, report, State.DONE, now=NOW) == ACCEPTED
    assert followed(context, sam) == [(State.DONE, Decision.KEPT, [asked, replied])]
    assert moderation(context, admin) == []
    assert in_catalog(context, sam) == [deck]


def test_ac2_an_administrator_removes_their_own_deck_and_allows_it_back(
    context: Context, sam: UUID
) -> None:
    admin = administrator(context, "admin")
    deck = public_deck(context, admin)
    report_deck(context, sam, deck, Category.OTHER, "Hors sujet", now=NOW)
    assert (followed(context, sam), in_catalog(context, sam)) == ([(State.SENT, None, [])], [deck])

    assert outcome(remove_deck, context, admin, deck, "Hors sujet", now=NOW) == ACCEPTED
    assert followed(context, sam) == [(State.DONE, Decision.REMOVED, [])]
    assert in_catalog(context, sam) == []
    # Being an administrator is not enough: the consent is given in the moderation.
    assert publishing(context, admin, deck) == NEEDS_CONSENT
    assert outcome(allow_republish, context, admin, deck, now=NOW) == ACCEPTED
    assert publishing(context, admin, deck) == ACCEPTED
    assert in_catalog(context, sam) == [deck]


def test_ac3_an_administrator_handles_the_reports_on_a_deck_they_handed_over(
    context: Context, alice: UUID, sam: UUID
) -> None:
    admin, nina = administrator(context, "admin"), account(context, "nina")
    deck = public_deck(context, admin)
    before = report_deck(context, sam, deck, Category.OTHER, "Envoyé avant", now=NOW)
    offer(context, admin, TargetKind.DECK, deck, "alice_d", now=NOW)
    (offered,) = my_offers(context, alice, now=NOW)
    answer(context, alice, offered.id, accept=True, now=NOW)
    assert read_deck(context, admin, deck, now=NOW).creator == "alice_d"
    later = NOW + timedelta(minutes=1)
    after = report_deck(context, nina, deck, Category.OTHER, "Envoyé après", now=later)

    assert moderation(context, admin) == [
        (before, "sam_k", "Envoyé avant", []),
        (after, "nina", "Envoyé après", []),
    ]

    for report in (before, after):
        assert outcome(comment, context, admin, report, "Je vérifie", now=NOW) == ACCEPTED
        assert outcome(set_state, context, admin, report, State.IN_PROGRESS, now=NOW) == ACCEPTED
    assert outcome(set_state, context, admin, before, State.DONE, now=NOW) == ACCEPTED
    # The removal closes the one still open, and leaves the other decision as it is.
    assert outcome(remove_deck, context, admin, deck, "Hors sujet", now=NOW) == ACCEPTED
    replied = [(True, "Je vérifie")]
    assert followed(context, sam) == [(State.DONE, Decision.KEPT, replied)]
    assert followed(context, nina) == [(State.DONE, Decision.REMOVED, replied)]
    assert in_catalog(context, sam) == []
    assert publishing(context, alice, deck) == NEEDS_CONSENT
    assert outcome(allow_republish, context, admin, deck, now=NOW) == ACCEPTED
    assert publishing(context, alice, deck) == ACCEPTED
    assert in_catalog(context, sam) == [deck]
