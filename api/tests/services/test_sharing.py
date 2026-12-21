"""CA-13, CA-14, CA-40, CA-44 and CA-45, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_accounts import rows
from tests.services.test_decks import new_deck

from learning_app_api.domain.access.right import Origin, Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Counts
from learning_app_api.services.accounts import change_profile, read_profile
from learning_app_api.services.context import (
    AccountRequired,
    Context,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.decks import (
    add_card,
    choose_for_review,
    delete_card,
    edit_card,
    list_cards,
    list_decks,
    read_deck,
)
from learning_app_api.services.imports import start_import
from learning_app_api.services.review import overview, rate_card, reset_card, suspend_card
from learning_app_api.services.sharing import (
    TargetKind,
    delete_old_invitations,
    known_persons,
    list_accesses,
    revoke,
    right_left,
    share,
)
from learning_app_api.services.trash import delete_now

DECK = TargetKind.DECK


def give(context: Context, person: UUID, deck: UUID, to: str, right: Right = Right.READ) -> None:
    share(context, person, DECK, deck, to, right, now=NOW)


def shared_deck(context: Context, owner: UUID, to: str, right: Right = Right.READ) -> tuple:
    deck = new_deck(context, owner, "Biologie")
    card = add_card(context, owner, deck, front="ADN", back="noyau", now=NOW).id
    give(context, owner, deck, to, right)
    return deck, card


def entries(context: Context, person: UUID, deck: UUID) -> list[tuple]:
    found = list_accesses(context, person, DECK, deck).entries
    return [(entry.name, entry.right, entry.origin) for entry in found]


def names(context: Context, person: UUID) -> list[str]:
    return [deck.name for deck in overview(context, person, now=NOW).decks]


def test_a_pseudonym_is_enough_and_the_address_stays_unknown(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "@SAM_K", Right.EDIT)

    (found,) = list_decks(context, sam)
    assert (found.id, found.right, found.creator) == (deck, Right.EDIT, "alice_d")
    assert entries(context, alice, deck) == [
        ("alice_d", Right.CREATE, Origin.CREATOR),
        ("sam_k", Right.EDIT, Origin.DIRECT),
    ]
    assert known_persons(context, alice) == ["sam_k"]


def test_reading_gives_a_progress_of_ones_own_and_nothing_to_change(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    edit_card(
        context,
        alice,
        card,
        kind=Kind.ONE_WAY,
        front="L'ADN",
        back="noyau",
        new_meaning=False,
        now=NOW,
    )

    (hers,), (his,) = list_cards(context, alice, deck), list_cards(context, sam, deck)
    assert (hers.started, his.started, his.content.front) == (False, True, "L'ADN")
    assert (his.can_edit, his.can_delete) == (False, False)
    for refused in (
        lambda: add_card(context, sam, deck, front="Q", back="R", now=NOW),
        lambda: edit_card(
            context, sam, card, kind=Kind.ONE_WAY, front="Q", back="R", new_meaning=False, now=NOW
        ),
        lambda: delete_card(context, sam, card, now=NOW),
        lambda: delete_now(context, sam, deck, now=NOW),
        lambda: give(context, sam, deck, "alice_d"),
        lambda: list_accesses(context, sam, DECK, deck),
        lambda: start_import(
            context, sam, b"a;b", file_name="a.csv", separator=None, deck_id=deck, now=NOW
        ),
    ):
        with pytest.raises(Forbidden):
            refused()
    suspend_card(context, sam, card, now=NOW)
    reset_card(context, sam, card)


def test_editing_adds_and_corrects_but_deletes_only_ones_own_cards(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    added = add_card(context, sam, deck, front="Q", back="R", now=NOW).id
    edit_card(context, sam, card, kind=Kind.ONE_WAY, front="a", back="b", new_meaning=True, now=NOW)
    with pytest.raises(Forbidden):
        delete_card(context, sam, card, now=NOW)
    delete_card(context, sam, added, now=NOW)
    assert len(list_cards(context, alice, deck)) == 1


def test_a_shared_deck_is_only_reviewed_once_added(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, _ = shared_deck(context, alice, "sam_k")
    assert (names(context, alice), names(context, sam)) == (["Biologie"], [])
    for wanted, expected in ((True, ["Biologie"]), (False, []), (True, ["Biologie"])):
        choose_for_review(context, sam, deck, wanted, now=NOW)
        assert names(context, sam) == expected
        assert read_deck(context, sam, deck, now=NOW).in_review is wanted
    assert overview(context, sam, now=NOW).decks[0].counts == Counts(new=1)


def test_an_address_waits_for_its_owner_and_never_says_if_they_have_an_account(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice, "Biologie")
    for address in ("sam_k@example.com", "Nina@Example.com"):
        give(context, alice, deck, address, Right.EDIT)
    waiting = list_accesses(context, alice, DECK, deck).entries[1:]
    assert [entry.name for entry in waiting] == ["sam_k@example.com", "nina@example.com"]
    assert len({(entry.right, entry.origin, entry.expires_at) for entry in waiting}) == 1

    nina = account(context, "nina")
    assert [found.id for found in list_decks(context, nina)] == [deck]
    read_deck(context, nina, deck, now=NOW)
    assert entries(context, alice, deck)[1:] == [
        ("nina", Right.EDIT, Origin.DIRECT),
        ("sam_k@example.com", Right.EDIT, Origin.INVITATION),
    ]
    assert read_deck(context, nina, deck, now=NOW).right is Right.EDIT


def test_the_address_is_hidden_from_the_others(context: Context, alice: UUID, sam: UUID) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.MANAGE)
    give(context, alice, deck, "nina@example.com")

    assert entries(context, sam, deck)[-1] == (None, Right.READ, Origin.INVITATION)


def test_an_expired_invitation_opens_nothing_and_its_address_is_deleted(
    context: Context, alice: UUID, set_clock
) -> None:
    deck = new_deck(context, alice, "Biologie")
    give(context, alice, deck, "nina@example.com")
    nina = account(context, "nina")
    assert delete_old_invitations(context, NOW + timedelta(days=29)) == 0
    later = NOW + timedelta(days=30)
    set_clock(later)

    assert list_decks(context, nina) == []
    with pytest.raises(NotFound):
        read_deck(context, nina, deck, now=later)
    assert (delete_old_invitations(context, later), rows(context, "invitations")) == (1, 0)


def test_inviting_again_replaces_the_invitation(context: Context, alice: UUID) -> None:
    deck = new_deck(context, alice, "Biologie")
    for right in (Right.EDIT, Right.READ):
        give(context, alice, deck, "nina@example.com", right)
    assert entries(context, alice, deck)[1:] == [
        ("nina@example.com", Right.READ, Origin.INVITATION)
    ]


@pytest.mark.parametrize(
    ("to", "code"),
    [
        ("inconnue", "person_unknown"),
        ("pas@une-adresse", "person_unknown"),
        ("", "person_unknown"),
        ("alice_d", "share_with_self"),
        ("ALICE_D@example.com", "share_with_self"),
    ],
)
def test_who_cannot_receive_a_deck(context: Context, alice: UUID, to: str, code: str) -> None:
    deck = new_deck(context, alice, "Biologie")
    with pytest.raises(Refused, match=code):
        give(context, alice, deck, to)


def test_sharing_needs_an_account(context: Context, lea: UUID, sam: UUID) -> None:
    deck = new_deck(context, lea, "Biologie")
    for person in (lea, None):
        with pytest.raises(AccountRequired):
            give(context, person, deck, "sam_k")


def test_without_the_right_any_more_the_deck_does_not_exist(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    choose_for_review(context, sam, deck, True, now=NOW)
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    (_, his) = list_accesses(context, alice, DECK, deck).entries
    assert right_left(context, alice, his.id) is None
    revoke(context, alice, his.id, now=NOW)

    assert (list_decks(context, sam), names(context, sam)) == ([], [])
    for refused in (
        lambda: read_deck(context, sam, deck, now=NOW),
        lambda: list_cards(context, sam, deck),
        lambda: choose_for_review(context, sam, deck, True, now=NOW),
        lambda: rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW),
    ):
        with pytest.raises(NotFound):
            refused()
    give(context, alice, deck, "sam_k")
    assert list_cards(context, sam, deck)[0].started
    assert names(context, sam) == ["Biologie"]


def test_a_new_pseudonym_changes_nothing_else(context: Context, alice: UUID, sam: UUID) -> None:
    deck, _ = shared_deck(context, alice, "sam_k", Right.EDIT)
    with pytest.raises(Refused, match="pseudonym_taken"):
        change_profile(context, sam, pseudonym="Alice_D", first_name="", last_name="")
    change_profile(context, sam, pseudonym="samuel", first_name="Sam", last_name=" ")

    profile = read_profile(context, sam, now=NOW)
    assert (profile.pseudonym, profile.first_name, profile.last_name) == ("samuel", "Sam", None)
    assert [found.right for found in list_decks(context, sam)] == [Right.EDIT]
    assert entries(context, alice, deck)[1][0] == "samuel"


def test_a_guest_has_no_profile(context: Context, lea: UUID) -> None:
    with pytest.raises(AccountRequired):
        change_profile(context, lea, pseudonym="lea", first_name="", last_name="")
