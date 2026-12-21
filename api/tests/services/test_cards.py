"""CA-02, CA-03, CA-16 and D-21: the kinds of cards, changing one, deleting it."""

from datetime import timedelta
from uuid import UUID, uuid7

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck, rows

from learning_app_api.domain.access.right import Right
from learning_app_api.domain.cards.content import Faces, Kind
from learning_app_api.domain.review.schedule import Grade
from learning_app_api.domain.review.session import Mode
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.decks import (
    add_card,
    delete_card,
    edit_card,
    list_cards,
    list_decks,
    preview_card,
    read_card,
)
from learning_app_api.services.review import open_review, rate_card, reset_card, undo_rating
from learning_app_api.services.selection import erase_deleted_cards
from learning_app_api.services.sharing import TargetKind, share
from learning_app_api.services.trash import delete_now
from learning_app_api.store import decks as store
from learning_app_api.store import review as review_store

THREE_HOLES = "Le {{c1::noyau}} contient l'{{c2::ADN}} et l'{{c3::ARN}}."


@pytest.fixture
def deck(context: Context, lea: UUID) -> UUID:
    return new_deck(context, lea)


def to_learn(context: Context, person: UUID, deck: UUID):
    return open_review(context, person, deck, mode=Mode.LEARN, now=NOW).cards


def rate(context: Context, person: UUID, card: UUID, part: str, *, rating: UUID | None = None):
    options = {"card_id": card, "part": part, "grade": Grade.GOOD, "now": NOW}
    return rate_card(context, person, rating or uuid7(), **options)


def test_both_ways_are_two_things_to_review(context: Context, lea: UUID, deck: UUID) -> None:
    card = add_card(
        context, lea, deck, kind=Kind.BOTH_WAYS, front="la cellule", back="the cell", now=NOW
    )
    assert [shown.faces.question for shown in to_learn(context, lea, deck)] == [
        "la cellule",
        "the cell",
    ]

    rate(context, lea, card.id, "front")

    assert [shown.part for shown in to_learn(context, lea, deck)] == ["back"]
    counts = open_review(context, lea, deck, now=NOW).counts
    assert (counts.new, counts.known) == (1, 1)


def test_each_hole_is_reviewed_on_its_own(context: Context, lea: UUID, deck: UUID) -> None:
    card = add_card(
        context, lea, deck, kind=Kind.CLOZE, front=THREE_HOLES, back="Deux acides.", now=NOW
    )
    shown = to_learn(context, lea, deck)
    assert [one.part for one in shown] == ["c1", "c2", "c3"]
    assert shown[1].faces == Faces(
        "Le noyau contient l'[…] et l'ARN.",
        "Le noyau contient l'==ADN== et l'ARN.",
        "Deux acides.",
    )

    rating = uuid7()
    rate(context, lea, card.id, "c2", rating=rating)
    assert [one.part for one in to_learn(context, lea, deck)] == ["c1", "c3"]
    assert undo_rating(context, lea, rating, now=NOW).part == "c2"
    assert len(to_learn(context, lea, deck)) == 3


def test_a_part_that_the_card_does_not_have(context: Context, lea: UUID, deck: UUID) -> None:
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW)
    for part in ("back", "c1", ""):
        with pytest.raises(NotFound, match="card_not_found"):
            rate(context, lea, card.id, part)


@pytest.mark.parametrize(
    ("kind", "new_meaning", "kept"),
    [
        (Kind.ONE_WAY, False, True),
        (Kind.ONE_WAY, True, False),
        (Kind.BOTH_WAYS, False, False),  # another kind is always another meaning
    ],
)
def test_changing_a_card(
    context: Context, lea: UUID, hugo: UUID, deck: UUID, kind, new_meaning, kept
) -> None:
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW).id
    rate(context, lea, card, "front")
    with context.database.write() as session:  # someone else reviews it too
        progress = review_store.find_progress(session, lea, (card, "front"))[0]
        review_store.add_rating(
            session, hugo, uuid7(), key=(card, "front"), grade=Grade.GOOD, after=progress, now=NOW
        )
    assert read_card(context, lea, card).reviewers == 2

    edit_card(
        context, lea, card, kind=kind, front="Q !", back="R", new_meaning=new_meaning, now=NOW
    )

    assert read_card(context, lea, card).content.front == "Q !"
    assert read_card(context, lea, card).reviewers == (2 if kept else 0)


def test_saving_without_a_change_keeps_everything(context: Context, lea: UUID, deck: UUID) -> None:
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW).id
    rate(context, lea, card, "front")
    edit_card(
        context, lea, card, kind=Kind.ONE_WAY, front=" Q ", back="R", new_meaning=True, now=NOW
    )

    assert read_card(context, lea, card).reviewers == 1


def test_a_correction_that_removes_a_hole(context: Context, lea: UUID, deck: UUID) -> None:
    card = add_card(context, lea, deck, kind=Kind.CLOZE, front=THREE_HOLES, back="", now=NOW).id
    for part in ("c1", "c3"):
        rate(context, lea, card, part)
    edit_card(
        context,
        lea,
        card,
        kind=Kind.CLOZE,
        front="Le {{c1::noyau}}",
        back="",
        new_meaning=False,
        now=NOW,
    )

    review = open_review(context, lea, deck, now=NOW)
    assert (review.counts.new, review.counts.known) == (0, 1)
    reset_card(context, lea, card)
    assert rows(context, "progress") == 0


def test_a_cloze_card_without_a_hole_is_refused(context: Context, lea: UUID, deck: UUID) -> None:
    with pytest.raises(Refused, match="front_without_hole"):
        add_card(context, lea, deck, kind=Kind.CLOZE, front="rien", back="", now=NOW)
    with pytest.raises(Refused, match="front_without_hole"):
        preview_card(context, Kind.CLOZE, "rien", "")
    assert list_cards(context, lea, deck) == []


def test_i_delete_my_card_then_my_deck(context: Context, lea: UUID, deck: UUID) -> None:
    cards = [add_card(context, lea, deck, front=f"Q{n}", back="R", now=NOW).id for n in range(2)]
    for card in cards:
        rate(context, lea, card, "front")

    delete_card(context, lea, cards[0], now=NOW)
    assert [card.id for card in list_cards(context, lea, deck)] == cards[1:]
    # What was deleted can come back for a few seconds (D-100), then nothing is left of it.
    assert erase_deleted_cards(context, NOW + timedelta(minutes=1)) == 1
    assert rows(context, "progress") == rows(context, "review_log") == 1

    delete_now(context, lea, deck, now=NOW)
    assert [found.name for found in list_decks(context, lea)] == ["Premier deck"]
    assert rows(context, "cards") == rows(context, "progress") == rows(context, "review_log") == 0


def test_someone_else_changes_and_deletes_nothing(
    context: Context, lea: UUID, hugo: UUID, deck: UUID
) -> None:
    card = add_card(context, lea, deck, front="Q", back="R", now=NOW).id
    for who in (hugo, None):
        for action in (
            lambda who: read_card(context, who, card),
            lambda who: delete_card(context, who, card, now=NOW),
            lambda who: edit_card(
                context,
                who,
                card,
                kind=Kind.ONE_WAY,
                front="X",
                back="X",
                new_meaning=False,
                now=NOW,
            ),
        ):
            with pytest.raises(NotFound, match="card_not_found"):
                action(who)
        with pytest.raises(NotFound, match="deck_not_found"):
            delete_now(context, who, deck, now=NOW)
    assert list_cards(context, lea, deck)[0].content.front == "Q"


def test_owning_a_deck_is_not_enough_to_delete_it(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice)
    card = add_card(context, alice, deck, front="Q", back="R", now=NOW).id
    share(context, alice, TargetKind.DECK, deck, "sam_k", Right.OWN, now=NOW)
    with pytest.raises(Forbidden):
        delete_now(context, sam, deck, now=NOW)
    with pytest.raises(Forbidden):
        delete_card(context, sam, card, now=NOW)
    with context.database.read() as session:
        assert store.find_card(session, card)
