import pytest

from learning_app_api.domain.cards.content import (
    Content,
    Faces,
    Kind,
    NoHole,
    clean_back,
    clean_front,
    faces_of,
    parts_of,
)

CLOZE = "La {{c2::mitochondrie::organite}} produit l'{{c1::ATP}}, oui l'{{c1::ATP}}."


def test_a_card_gives_one_part_per_thing_to_remember() -> None:
    assert parts_of(Kind.ONE_WAY, None) == ["front"]
    assert parts_of(Kind.BOTH_WAYS, None) == ["front", "back"]
    assert parts_of(Kind.CLOZE, CLOZE) == ["c1", "c2"]
    assert parts_of(Kind.CLOZE, "{{c10::a}} {{c9::b}} {{c1::c}}") == ["c1", "c9", "c10"]


def test_both_ways_ask_each_face() -> None:
    card = Content(Kind.BOTH_WAYS, "la cellule", "the cell")

    assert faces_of(card, "front") == Faces("la cellule", "the cell")
    assert faces_of(card, "back") == Faces("the cell", "la cellule")


def test_a_hole_hides_only_its_own_number() -> None:
    card = Content(Kind.CLOZE, CLOZE, "L'ATP est une réserve d'énergie.")

    assert faces_of(card, "c1") == Faces(
        "La mitochondrie produit l'[…], oui l'[…].",
        "La mitochondrie produit l'==ATP==, oui l'==ATP==.",
        "L'ATP est une réserve d'énergie.",
    )
    assert faces_of(card, "c2").question == "La [organite] produit l'ATP, oui l'ATP."


def test_holes_can_span_lines_and_follow_each_other() -> None:
    card = Content(Kind.CLOZE, "{{c1::a\nb}}{{c2::c}}", "")

    assert faces_of(card, "c1").question == "[…]c"
    assert faces_of(card, "c2").question == "a\nb[…]"


@pytest.mark.parametrize("text", ["sans trou", "{{c0::a}}", "{{c1:a}}", "{{::a}}", "{c1::a}"])
def test_a_cloze_text_without_a_hole_is_refused(text) -> None:
    with pytest.raises(NoHole):
        clean_front(Kind.CLOZE, text, max_chars=100)
    assert clean_front(Kind.ONE_WAY, text, max_chars=100) == text


def test_only_a_cloze_card_can_have_an_empty_back() -> None:
    assert clean_back(Kind.CLOZE, " ", max_chars=10) == ""
    with pytest.raises(ValueError, match="empty"):
        clean_back(Kind.BOTH_WAYS, " ", max_chars=10)


def test_a_hostile_text_takes_a_reasonable_time() -> None:
    parts_of(Kind.CLOZE, "{{c1::" * 1_600 + "::" * 200)
