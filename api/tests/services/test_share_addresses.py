"""s50: what counts as an address where nothing proves one, and who is told so (D-163). With the
database."""

from uuid import UUID, uuid7

from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import tag
from tests.services.test_no_email_sharing import ACCEPTED, NEEDS_PSEUDONYM, without_google
from tests.services.test_passwords import outcome
from tests.whole_database import read_all

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.groups.invitees import Line
from learning_app_api.services.context import (
    AccountRequired,
    Context,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.groups import preview_invitees
from learning_app_api.services.sharing import TargetKind, share

DECK, LABEL = TargetKind.DECK, TargetKind.LABEL
NOBODY = (Refused, "person_unknown", None)


def test_only_a_whole_address_is_told_to_give_a_pseudonym(
    context: Context, make_settings, alice: UUID
) -> None:
    account(context, "nina")
    deck = new_deck(context, alice, "Biologie")
    instance = without_google(context, make_settings)
    before = read_all(context.database)
    refused = {
        "nina@example.com": NEEDS_PSEUDONYM,
        "  nina@example.com ": NEEDS_PSEUDONYM,
        "NINA@Example.COM": NEEDS_PSEUDONYM,
        "<nina@example.com>": NEEDS_PSEUDONYM,
        "mailto:nina@example.com": NEEDS_PSEUDONYM,
        # Not an address, and no pseudonym has these characters.
        "nina@example": NOBODY,
        "@nina@example.com": NOBODY,
        "Nina <nina@example.com>": NOBODY,
        "nina\N{FULLWIDTH COMMERCIAL AT}example.com": NOBODY,
        "nina@example\N{FULLWIDTH FULL STOP}com": NOBODY,
    }

    def told(to: str) -> tuple[object, ...]:
        return outcome(share, instance, alice, DECK, deck, to, Right.READ, now=NOW)

    def lines(typed: str) -> list[Line]:
        return [one.line for one in preview_invitees(instance, alice, typed).lines]

    assert {typed: told(typed) for typed in refused} == refused
    assert {typed: lines(typed) for typed in refused} == dict.fromkeys(refused, [Line.UNKNOWN])
    assert read_all(context.database) == before
    # The "@" shown on screen is part of no address.
    assert (told("@nina"), lines("@nina")) == (ACCEPTED, [Line.PSEUDONYM])


def test_without_the_right_an_address_is_refused_as_before(
    context: Context, make_settings, alice: UUID, sam: UUID, lea: UUID
) -> None:
    deck, lent = new_deck(context, lea, "Chimie"), new_deck(context, alice, "Biologie")
    share(context, alice, DECK, lent, "sam_k", Right.READ, now=NOW)
    label = tag(context, sam, lent, "À revoir")
    instance = without_google(context, make_settings)

    def told(person: UUID | None, kind: TargetKind, target: UUID) -> tuple[object, ...]:
        to = "nina@example.com"
        return outcome(share, instance, person, kind, target, to, Right.READ, now=NOW)

    # Lea has a deck, but no account.
    assert told(lea, DECK, deck)[0] is AccountRequired
    assert told(sam, DECK, lent)[:2] == (Forbidden, "right_too_low")
    assert told(sam, DECK, uuid7())[:2] == (NotFound, "deck_not_found")
    # Sam may share his own tag: the address comes before what the tag holds.
    assert told(sam, LABEL, label) == NEEDS_PSEUDONYM
