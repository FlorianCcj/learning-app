"""CA-68 and CA-102, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_folders import folder, tag
from tests.services.test_selection import cards_in

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.accounts import Identity
from learning_app_api.domain.cards.content import FRONT, Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.accounts import sign_in
from learning_app_api.services.context import AccountRequired, Context, Forbidden, NotFound, Refused
from learning_app_api.services.copies import copy_deck
from learning_app_api.services.decks import edit_card, read_deck
from learning_app_api.services.labels import label_deck, list_labels
from learning_app_api.services.reading_links import (
    create_link,
    delete_old_links,
    list_links,
    open_link,
    revoke_link,
)
from learning_app_api.services.review import rate_card
from learning_app_api.services.sessions import identify
from learning_app_api.services.sharing import TargetKind, share
from learning_app_api.store import review as review_store

DECK = TargetKind.DECK
LABEL = TargetKind.LABEL


def guest(context: Context, token: str) -> UUID:
    """Someone without an account who opens the link."""
    opened = open_link(context, None, token, now=NOW)
    assert opened.new_session
    return person_of(context, opened.new_session)


def test_a_link_lets_someone_without_an_account_review(context: Context, alice: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    (card,) = cards_in(context, alice, deck, 1)
    link = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    opened = open_link(context, None, link.token, now=NOW)
    assert (opened.kind, opened.id) == (DECK, deck)
    someone = person_of(context, opened.new_session)

    assert read_deck(context, someone, deck, now=NOW).right is Right.READ
    rate_card(context, someone, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    with pytest.raises(Forbidden):
        edit_card(
            context,
            someone,
            card,
            kind=Kind.ONE_WAY,
            front="a",
            back="b",
            new_meaning=False,
            now=NOW,
        )
    with pytest.raises(AccountRequired):
        copy_deck(context, someone, deck, now=NOW)
    (summary,) = list_links(context, alice, DECK, deck, now=NOW)
    assert (summary.use_count, summary.max_uses) == (1, None)
    assert summary.expires_at == NOW + timedelta(days=30)


def test_the_same_browser_counts_once(context: Context, alice: UUID) -> None:
    deck = new_deck(context, alice)
    link = create_link(context, alice, DECK, deck, max_uses=1, days=30, now=NOW)
    someone = guest(context, link.token)
    for _ in range(2):
        assert open_link(context, someone, link.token, now=NOW).new_session is None
    with pytest.raises(Refused, match="reading_link_used_up"):
        open_link(context, None, link.token, now=NOW)
    assert list_links(context, alice, DECK, deck, now=NOW)[0].use_count == 1


def test_a_revoked_or_expired_link_gives_nothing_any_more(
    context: Context, alice: UUID, set_clock
) -> None:
    deck = new_deck(context, alice)
    first = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    second = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    one, two = guest(context, first.token), guest(context, second.token)
    revoke_link(context, alice, first.id)
    with pytest.raises(NotFound):
        read_deck(context, one, deck, now=NOW)
    with pytest.raises(NotFound):
        open_link(context, None, first.token, now=NOW)

    later = NOW + timedelta(days=31)
    set_clock(later)
    with pytest.raises(NotFound):
        read_deck(context, two, deck, now=later)
    with pytest.raises(NotFound):
        open_link(context, None, second.token, now=later)
    assert delete_old_links(context, later) == 1


def test_only_who_manages_makes_and_takes_back_links(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice)
    share(context, alice, DECK, deck, "sam_k", Right.EDIT, now=NOW)
    with pytest.raises(Forbidden):
        create_link(context, sam, DECK, deck, max_uses=None, days=30, now=NOW)
    link = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    for refused in (
        lambda: revoke_link(context, sam, link.id),
        lambda: list_links(context, sam, DECK, deck, now=NOW),
    ):
        with pytest.raises(Forbidden):
            refused()
    with pytest.raises(NotFound):
        create_link(context, account(context, "eve"), DECK, deck, max_uses=None, days=30, now=NOW)
    with pytest.raises(Refused, match="reading_link_uses"):
        create_link(context, alice, DECK, deck, max_uses=0, days=30, now=NOW)
    with pytest.raises(Refused, match="reading_link_days"):
        create_link(context, alice, DECK, deck, max_uses=None, days=366, now=NOW)
    with pytest.raises(Refused, match="reading_link_target"):
        create_link(context, alice, TargetKind.CARD, deck, max_uses=None, days=30, now=NOW)


def test_a_link_to_a_folder(context: Context, alice: UUID, sam: UUID) -> None:
    label, deck = folder(context, alice, "sam_k")
    link = create_link(context, alice, TargetKind.LABEL, label, max_uses=None, days=30, now=NOW)
    someone = guest(context, link.token)
    assert read_deck(context, someone, deck, now=NOW).right is Right.READ


def test_without_use_without_an_account_no_link(
    context: Context, alice: UUID, make_settings, database_url: str
) -> None:
    deck = new_deck(context, alice)
    link = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    closed = Context.open(make_settings(database_url=database_url, anonymous_enabled=False))
    with pytest.raises(Refused, match="reading_links_disabled"):
        create_link(closed, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    with pytest.raises(NotFound):
        open_link(closed, None, link.token, now=NOW)


def test_signing_in_keeps_the_progress_of_the_account(context: Context, alice: UUID) -> None:
    deck = new_deck(context, alice)
    known, other = cards_in(context, alice, deck, 2)
    link = create_link(context, alice, DECK, deck, max_uses=None, days=30, now=NOW)
    sam = account(context, "sam")
    open_link(context, sam, link.token, now=NOW)
    rate_card(context, sam, uuid7(), card_id=known, grade=Grade.EASY, now=NOW)
    before = progress_of(context, sam, known)
    someone = guest(context, link.token)
    for card in (known, other):
        rate_card(context, someone, uuid7(), card_id=card, grade=Grade.AGAIN, now=NOW)
    theirs = progress_of(context, someone, other)
    sign_in(context, Identity("google-sam", "sam@example.com"), visitor=someone, now=NOW)

    assert progress_of(context, sam, known) == before
    assert progress_of(context, sam, other) == theirs
    assert list_links(context, alice, DECK, deck, now=NOW)[0].use_count == 1


def progress_of(context: Context, person: UUID, card: UUID):
    with context.database.read() as session:
        found = review_store.find_progress(session, person, (card, FRONT))
        assert found
        return found[0]


def person_of(context: Context, token: str | None) -> UUID:
    found = identify(context, token, now=NOW)
    assert found
    return found


def test_a_tag_with_a_link_is_a_folder(context: Context, alice: UUID, sam: UUID) -> None:
    """D-39, D-97: what a link shows is checked when it is made, and after: putting a deck one
    only reads into a label that has a link is refused, as for any shared folder (#21)."""
    mine = new_deck(context, sam, "Vide")
    label = tag(context, sam, mine, "T")
    label_deck(context, sam, mine, [], now=NOW)
    link = create_link(context, sam, LABEL, label, max_uses=None, days=30, now=NOW)
    deck = new_deck(context, alice, "Privé")
    share(context, alice, DECK, deck, "sam_k", Right.READ, now=NOW)
    with pytest.raises(Refused):
        label_deck(context, sam, deck, ["T"], now=NOW)
    someone = guest(context, link.token)
    with pytest.raises(NotFound):
        read_deck(context, someone, deck, now=NOW)


def test_a_folder_shown_by_a_link_only_is_back_to_a_tag_once_revoked(
    context: Context, sam: UUID
) -> None:
    mine = new_deck(context, sam, "Vide")
    label = tag(context, sam, mine, "T")
    link = create_link(context, sam, LABEL, label, max_uses=None, days=30, now=NOW)
    assert "T" not in [found.name for found in list_labels(context, sam)]
    revoke_link(context, sam, link.id)
    assert "T" in [found.name for found in list_labels(context, sam)]


@pytest.mark.parametrize("person", ["lea", None])
def test_without_an_account_no_link(context: Context, lea: UUID, person: str | None) -> None:
    """#49, D-45: sharing needs an account, whatever the screen shows."""
    deck = new_deck(context, lea, "Analyse")
    with pytest.raises(AccountRequired):
        create_link(context, lea if person else None, DECK, deck, max_uses=None, days=30, now=NOW)
    assert list_links(context, lea, DECK, deck, now=NOW) == []
