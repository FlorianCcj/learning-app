"""CA-23, CA-48, CA-75 and CA-84, with the database."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW, account
from tests.services.test_decks import new_deck
from tests.services.test_delegation import access_of
from tests.services.test_selection import cards_in
from tests.services.test_sharing import give, shared_deck

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Kind as CardKind
from learning_app_api.domain.notifications.kinds import (
    IMPOSED,
    TYPES,
    NotificationKind,
    NotificationType,
)
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.services.accounts import change_profile, read_profile
from learning_app_api.services.card_errors import close_error, read_error, report_error
from learning_app_api.services.context import (
    AccountRequired,
    Context,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.decks import edit_card, list_cards, list_decks
from learning_app_api.services.notifications import (
    Opens,
    Shown,
    change_setting,
    forget_old_notifications,
    list_notifications,
    list_settings,
    mark_read,
)
from learning_app_api.services.review import rate_card, suspend_for_all
from learning_app_api.services.selection import Correction, correct
from learning_app_api.services.sharing import TargetKind, list_accesses, revoke, share


def told(context: Context, person: UUID, **only) -> list[Shown]:
    return list_notifications(context, person, **only, size=50)


def kinds(context: Context, person: UUID) -> list[NotificationKind]:
    return [shown.kind for shown in told(context, person)]


def test_a_read_notification_leaves_the_bell_and_stays_in_the_history(
    context: Context, alice: UUID, sam: UUID
) -> None:
    first, _ = shared_deck(context, alice, "sam_k")
    second, _ = shared_deck(context, alice, "sam_k", Right.EDIT)
    newest, oldest = told(context, sam)
    assert (newest.kind, newest.actor, newest.target) == (
        NotificationKind.SHARE_RECEIVED,
        "alice_d",
        (Opens.DECK, second),
    )
    assert newest.params == {"name": "Biologie", "right": "edit"}
    assert read_profile(context, sam, now=NOW).unread_notifications == 2

    mark_read(context, sam, oldest.id, now=NOW)
    assert [shown.id for shown in told(context, sam, unread=True)] == [newest.id]
    assert [shown.read for shown in told(context, sam)] == [False, True]
    assert told(context, sam, before=newest.id)[0].target == (Opens.DECK, first)
    mark_read(context, sam, now=NOW)
    assert told(context, sam, unread=True) == []
    assert told(context, sam, type_=NotificationType.ACCESS_LOST) == []
    assert len(told(context, sam, type_=NotificationType.SHARE)) == 2


def test_only_mine(context: Context, alice: UUID, sam: UUID) -> None:
    shared_deck(context, alice, "sam_k")
    assert told(context, alice) == []
    mark_read(context, alice, told(context, sam)[0].id, now=NOW)
    mark_read(context, alice, now=NOW)
    assert len(told(context, sam, unread=True)) == 1
    with pytest.raises(AccountRequired):
        told(context, None)


def test_a_lost_access_is_told_and_the_text_stays(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    revoke(context, alice, access_of(context, alice, deck, "sam_k"), now=NOW)

    lost, received = told(context, sam)
    assert (lost.kind, lost.params, lost.target) == (
        NotificationKind.ACCESS_LOST,
        {"name": "Biologie"},
        None,
    )
    assert (received.params["name"], received.target) == ("Biologie", None)
    give(context, alice, deck, "sam_k")
    assert list_cards(context, sam, deck)[0].started


def test_what_is_not_worth_telling(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k", Right.EDIT)
    share(context, alice, TargetKind.CARD, card, "sam_k", Right.READ, now=NOW)
    before = kinds(context, sam)
    # The same right again, a lower one, and one of two ways to the same card.
    give(context, alice, deck, "sam_k", Right.EDIT)
    give(context, alice, deck, "sam_k", Right.READ)
    found = [
        e
        for e in list_accesses(context, alice, TargetKind.CARD, card).entries
        if e.id and e.name == "sam_k"
    ]
    revoke(context, alice, found[0].id, now=NOW)
    assert kinds(context, sam) == before
    revoke(context, sam, access_of(context, alice, deck, "sam_k"), now=NOW)
    assert kinds(context, sam) == before


def test_a_share_to_an_address_is_told_with_or_without_an_account(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice)
    for to in ("sam_k@example.com", "nina@example.com"):
        give(context, alice, deck, to)
    nina = account(context, "nina")
    for person in (sam, nina):
        (shown,) = told(context, person)
        assert (shown.kind, shown.target) == (NotificationKind.SHARE_RECEIVED, (Opens.DECK, deck))
    assert "example.com" not in str(told(context, nina))


def test_a_type_can_be_turned_off_but_not_the_imposed_ones(
    context: Context, alice: UUID, sam: UUID
) -> None:
    settings = list_settings(context, sam)
    assert {setting.type for setting in settings if setting.imposed} == IMPOSED
    assert all(setting.enabled for setting in settings)
    change_setting(context, sam, NotificationType.SHARE, False)
    shared_deck(context, alice, "sam_k")
    assert told(context, sam) == []
    change_setting(context, sam, NotificationType.SHARE, True)
    shared_deck(context, alice, "sam_k")
    assert len(told(context, sam)) == 1
    for type_ in IMPOSED:
        with pytest.raises(Refused, match="notification_imposed"):
            change_setting(context, sam, type_, False)
    assert TYPES.keys() == set(NotificationKind)


def test_those_who_know_the_cards_are_told_once(context: Context, alice: UUID, sam: UUID) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    account(context, "nina")
    give(context, alice, deck, "nina")
    cards = cards_in(context, alice, deck, 3)
    for person in (alice, sam):
        for known in cards:
            rate_card(context, person, uuid7(), card_id=known, grade=Grade.GOOD, now=NOW)
    corrections = [
        Correction(one, CardKind.ONE_WAY, "new", str(n), new_meaning=n > 0, version=None)
        for n, one in enumerate(cards)
    ]
    correct(context, alice, corrections, now=NOW)
    (reset, _) = told(context, sam)
    assert (reset.kind, reset.params) == (
        NotificationKind.CARDS_RESET,
        {"name": "Biologie", "count": 2},
    )
    suspend_for_all(context, alice, cards[0], now=NOW)
    assert (told(context, sam)[0].kind, told(context, sam)[0].params["name"]) == (
        NotificationKind.CARD_SUSPENDED,
        "new",
    )
    assert told(context, alice) == []


def test_an_error_goes_to_those_who_can_correct_it(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck, card = shared_deck(context, alice, "sam_k")
    nina = account(context, "nina")
    hugo = account(context, "hugo_l")
    give(context, alice, deck, "nina", Right.EDIT)
    give(context, alice, deck, "hugo_l")
    report_error(context, sam, card, " le noyau ? ", now=NOW)

    for editor in (alice, nina):
        shown = told(context, editor)[0]
        assert (shown.kind, shown.actor, shown.target[0]) == (
            NotificationKind.CARD_ERROR,
            "sam_k",
            Opens.CARD_ERROR,
        )
    assert NotificationKind.CARD_ERROR not in kinds(context, hugo)
    error = told(context, alice)[0].target[1]
    found = read_error(context, nina, error)
    assert (found.message, found.author, found.content.front) == ("le noyau ?", "sam_k", "ADN")
    for person in (sam, hugo):
        with pytest.raises(Forbidden):
            read_error(context, person, error)
        with pytest.raises(Forbidden):
            close_error(context, person, error, fixed=True, now=NOW)
    for _ in range(2):
        close_error(context, nina, error, fixed=True, now=NOW)
    assert kinds(context, sam) == [
        NotificationKind.CARD_ERROR_FIXED,
        NotificationKind.SHARE_RECEIVED,
    ]
    assert read_error(context, alice, error).closed


def test_who_cannot_report_an_error(context: Context, alice: UUID, sam: UUID) -> None:
    (card,) = cards_in(context, alice, new_deck(context, alice), 1)
    with pytest.raises(NotFound):
        report_error(context, sam, card, "x", now=NOW)
    with pytest.raises(AccountRequired):
        report_error(context, None, card, "x", now=NOW)
    with pytest.raises(Refused, match="message_empty"):
        report_error(context, alice, card, " ", now=NOW)
    with pytest.raises(Refused, match="message_too_long"):
        report_error(context, alice, card, "x" * 1001, now=NOW)


def test_a_new_pseudonym_shows_in_the_old_ones(context: Context, alice: UUID, sam: UUID) -> None:
    shared_deck(context, alice, "sam_k")
    change_profile(context, alice, pseudonym="alix", first_name="", last_name="")
    assert told(context, sam)[0].actor == "alix"


def test_old_ones_are_forgotten(context: Context, alice: UUID, sam: UUID) -> None:
    shared_deck(context, alice, "sam_k")
    assert forget_old_notifications(context, NOW + timedelta(days=180)) == 0
    assert forget_old_notifications(context, NOW + timedelta(days=180, seconds=1)) == 1
    assert told(context, sam) == []


def test_a_card_changed_alone_does_not_name_its_deck(
    context: Context, alice: UUID, sam: UUID
) -> None:
    deck = new_deck(context, alice)
    (card,) = cards_in(context, alice, deck, 1)
    share(context, alice, TargetKind.CARD, card, "sam_k", Right.READ, now=NOW)
    rate_card(context, sam, uuid7(), card_id=card, grade=Grade.GOOD, now=NOW)
    change = {"kind": CardKind.ONE_WAY, "front": "new", "back": "x", "new_meaning": True}
    edit_card(context, alice, card, **change, now=NOW)
    reset = told(context, sam)[0]
    assert (reset.kind, reset.params, reset.target) == (
        NotificationKind.CARDS_RESET,
        {"count": 1},
        None,
    )
    assert list_decks(context, sam) == []
