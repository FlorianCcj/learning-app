"""s50: without Google, an address opens nothing, so nothing is shared with one (D-163). With the
database. The people here come from the fake Google, before the mode changed: their address is
proven, so the refusal can only come from the mode."""

from dataclasses import replace
from uuid import UUID

from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import tag
from tests.services.test_passwords import SIGNED_IN, outcome
from tests.whole_database import places_of, read_all

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.groups.invitees import Line
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.decks import add_card
from learning_app_api.services.groups import (
    InvitationState,
    create_group,
    invite,
    my_invitations,
    preview_invitees,
    read_group,
)
from learning_app_api.services.notifications import list_notifications
from learning_app_api.services.sharing import TargetKind, share

# What `outcome` says when nothing is refused.
ACCEPTED = SIGNED_IN
NEEDS_PSEUDONYM = (Refused, "share_needs_pseudonym", None)


def without_google(context: Context, make_settings) -> Context:
    """The same instance and the same database, once people sign in with a password only."""
    settings = make_settings(auth_mode="password", database_url=context.settings.database_url)
    return replace(context, settings=settings)


def test_ac1_an_address_is_refused_for_a_deck_a_card_and_a_folder(
    context: Context, make_settings, alice: UUID, sam: UUID
) -> None:
    account(context, "omar")
    deck, other = new_deck(context, alice, "Biologie"), new_deck(context, alice, "Analyse")
    card = add_card(context, alice, deck, front="ADN", back="noyau", now=NOW).id
    label, folder = tag(context, alice, deck, "À revoir"), tag(context, alice, other, "Maths")
    share(context, alice, TargetKind.LABEL, folder, "sam_k", Right.READ, now=NOW)
    # An invitation sent while the addresses were proven: trying again must not change it either.
    share(context, alice, TargetKind.DECK, deck, "nina@example.com", Right.READ, now=NOW)
    assert places_of(context.database, "nina@example.com") == {("invitations", "email")}
    before = read_all(context.database)
    instance = without_google(context, make_settings)
    targets = {
        "deck": (TargetKind.DECK, deck),
        "card": (TargetKind.CARD, card),
        "tag": (TargetKind.LABEL, label),
        "folder": (TargetKind.LABEL, folder),
    }

    def sharing_with(to: str) -> dict[str, tuple[object, ...]]:
        return {
            name: outcome(share, instance, alice, *target, to, Right.EDIT, now=NOW)
            for name, target in targets.items()
        }

    # Nobody has the first address; the second one is the address of an account.
    told = {to: sharing_with(to) for to in ("nina@example.com", "sam_k@example.com")}
    assert told == dict.fromkeys(told, dict.fromkeys(targets, NEEDS_PSEUDONYM))
    assert read_all(context.database) == before
    # The same with a pseudonym is accepted: each refusal came from the address.
    assert sharing_with("omar") == dict.fromkeys(targets, ACCEPTED)


def test_ac2_only_the_pseudonyms_of_a_list_are_invited(
    context: Context, make_settings, alice: UUID, sam: UUID
) -> None:
    nina, omar = account(context, "nina_bio"), account(context, "omar")
    instance = without_google(context, make_settings)
    expected = [
        ("@sam_k", Line.PSEUDONYM),
        ("nina_bio", Line.PSEUDONYM),
        ("SAM_K", Line.DUPLICATE),
        # Nobody has it. Written twice, it is still not recognized, rather than a duplicate.
        ("ghost@example.com", Line.UNKNOWN),
        ("Ghost@Example.com", Line.UNKNOWN),
        # The address of an account that Google opened, then the one of who invites.
        ("omar@example.com", Line.UNKNOWN),
        ("alice_d@example.com", Line.UNKNOWN),
    ]
    pasted = "\n".join(text for text, _ in expected)

    preview = preview_invitees(instance, alice, pasted)
    assert [(one.text, one.line) for one in preview.lines] == expected
    assert preview.to_invite == 2

    # Nothing requires the preview: the list is sent as it was pasted, addresses included.
    created = create_group(instance, alice, "Classe", pasted, now=NOW)
    completed = create_group(instance, alice, "Club", "", now=NOW)
    assert invite(instance, alice, completed, pasted, now=NOW) == 2
    for group in (created, completed):
        # Alice sees the addresses that she invited (D-64): there are none.
        sent = read_group(instance, alice, group, now=NOW).invitations
        assert sorted((one.to, one.state) for one in sent) == [
            ("nina_bio", InvitationState.WAITING),
            ("sam_k", InvitationState.WAITING),
        ]
    assert places_of(context.database, "ghost") == places_of(context.database, "Ghost") == set()

    def received(person: UUID) -> tuple[list[str], list[object]]:
        return (
            sorted(one.group_name for one in my_invitations(instance, person, now=NOW)),
            sorted(news.params["name"] for news in list_notifications(instance, person, size=20)),
        )

    both = ["Classe", "Club"]
    assert {person: received(person) for person in (sam, nina, omar)} == {
        sam: (both, both),
        nina: (both, both),
        omar: ([], []),
    }
