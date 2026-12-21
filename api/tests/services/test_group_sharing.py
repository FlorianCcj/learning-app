"""CA-17, CA-30, CA-46, CA-47, CA-59 and CA-83, with the database."""

from uuid import UUID

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import put_in, tag
from tests.services.test_groups import accept
from tests.services.test_notifications import kinds
from tests.services.test_selection import cards_in

from learning_app_api.domain.access.right import Origin, Right
from learning_app_api.domain.cards.content import Kind
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services.context import Context, Forbidden, NotFound
from learning_app_api.services.decks import (
    choose_for_review,
    edit_card,
    list_decks,
    read_deck,
)
from learning_app_api.services.groups import (
    create_group,
    invite,
    leave_group,
    read_group,
    remove_member,
    set_moderator,
)
from learning_app_api.services.review import overview
from learning_app_api.services.sharing import (
    TargetKind,
    list_accesses,
    revoke,
    share,
    share_with_group,
)

DECK, LABEL = TargetKind.DECK, TargetKind.LABEL


def classroom(context: Context, owner: UUID, *names: str) -> tuple[UUID, dict[str, UUID]]:
    """A group whose invited people accepted."""
    people = {name: account(context, name) for name in names}
    group = create_group(context, owner, "élève-2nde", "\n".join(names), now=NOW)
    for person in people.values():
        accept(context, person)
    return group, people


def decks_of(context: Context, person: UUID) -> list[str]:
    return sorted(deck.name for deck in list_decks(context, person))


def test_a_folder_given_to_a_group_opens_to_its_members(context: Context, alice: UUID) -> None:
    group, people = classroom(context, alice, "lea", "hugo")
    analyse = new_deck(context, alice, "Analyse")
    label = tag(context, alice, analyse, "2nde")
    share_with_group(context, alice, LABEL, label, group, Right.READ, now=NOW)
    lea = people["lea"]
    assert decks_of(context, lea) == ["Analyse"]
    assert read_deck(context, lea, analyse, now=NOW).right is Right.READ
    assert NotificationKind.SHARE_RECEIVED in kinds(context, lea)
    choose_for_review(context, lea, analyse, True, now=NOW)
    assert [deck.name for deck in overview(context, lea, now=NOW).decks] == ["Analyse"]

    probas = new_deck(context, alice, "Probas")
    put_in(context, alice, label, deck_id=probas, now=NOW)
    assert decks_of(context, lea) == ["Analyse", "Probas"]
    lea_membership = next(
        m.id for m in read_group(context, alice, group, now=NOW).members if m.pseudonym == "lea"
    )
    remove_member(context, alice, lea_membership)
    assert decks_of(context, lea) == []
    assert decks_of(context, people["hugo"]) == ["Analyse", "Probas"]


def test_until_accepted_the_group_gives_nothing(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "nina", now=NOW)
    nina = account(context, "nina")
    invite(context, alice, group, "nina", now=NOW)
    deck = new_deck(context, alice, "Analyse")
    share_with_group(context, alice, DECK, deck, group, Right.READ, now=NOW)
    with pytest.raises(NotFound):
        read_deck(context, nina, deck, now=NOW)
    accept(context, nina)
    assert read_deck(context, nina, deck, now=NOW).right is Right.READ


def test_a_group_of_editors(context: Context, alice: UUID, sam: UUID) -> None:
    """CA-17: I moderate "prof-maths" and give it the edition of my deck."""
    group = create_group(context, alice, "prof-maths", "sam_k\nlea\nhugo", now=NOW)
    lea, hugo = account(context, "lea"), account(context, "hugo")
    invite(context, alice, group, "lea\nhugo", now=NOW)
    for person in (sam, lea, hugo):
        accept(context, person)
    members = {m.pseudonym: m.id for m in read_group(context, alice, group, now=NOW).members}
    set_moderator(context, alice, members["sam_k"], True)
    deck = new_deck(context, sam, "Algèbre")
    (card,) = cards_in(context, sam, deck, 1)
    share_with_group(context, sam, DECK, deck, group, Right.EDIT, now=NOW)
    edit_card(
        context, lea, card, kind=Kind.ONE_WAY, front="a", back="b", new_meaning=False, now=NOW
    )

    remove_member(context, sam, members["lea"])
    leave_group(context, hugo, group)
    for gone in (lea, hugo):
        with pytest.raises(NotFound):
            read_deck(context, gone, deck, now=NOW)


def test_neither_a_member_nor_a_moderator_gets_more_than_the_group(
    context: Context, alice: UUID, sam: UUID
) -> None:
    group, people = classroom(context, alice, "lea")
    invite(context, alice, group, "sam_k", now=NOW)
    accept(context, sam)
    members = {m.pseudonym: m.id for m in read_group(context, alice, group, now=NOW).members}
    set_moderator(context, alice, members["sam_k"], True)
    deck = new_deck(context, alice, "Analyse")
    (card,) = cards_in(context, alice, deck, 1)
    share_with_group(context, alice, DECK, deck, group, Right.READ, now=NOW)

    lea = people["lea"]
    mine = new_deck(context, lea, "Mien")
    for refused in (
        lambda: edit_card(
            context, sam, card, kind=Kind.ONE_WAY, front="a", back="b", new_meaning=False, now=NOW
        ),
        lambda: share(context, sam, DECK, deck, "lea", Right.READ, now=NOW),
        lambda: share_with_group(context, sam, DECK, deck, group, Right.EDIT, now=NOW),
        lambda: share_with_group(context, lea, DECK, mine, group, Right.READ, now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()
    with pytest.raises(NotFound):
        eve = account(context, "eve")
        share_with_group(context, eve, DECK, new_deck(context, eve), group, Right.READ, now=NOW)


def test_the_accesses_name_the_group_and_take_it_back(context: Context, alice: UUID) -> None:
    group, people = classroom(context, alice, "lea")
    deck = new_deck(context, alice, "Analyse")
    share_with_group(context, alice, DECK, deck, group, Right.READ, now=NOW)
    entries = list_accesses(context, alice, DECK, deck).entries
    (given,) = [entry for entry in entries if entry.group]
    assert (given.group, given.origin, given.name, given.right) == (
        "élève-2nde",
        Origin.GROUP,
        None,
        Right.READ,
    )
    revoke(context, alice, given.id, now=NOW)
    assert decks_of(context, people["lea"]) == []
    assert kinds(context, people["lea"])[0] is NotificationKind.ACCESS_LOST
