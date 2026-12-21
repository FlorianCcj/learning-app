"""What a person types in a name or on the face of a card."""

import pytest

from learning_app_api.domain.cards.text import TextProblem, TextRefused, clean_line, clean_text


def test_a_name_is_on_one_line() -> None:
    assert clean_line("  Biologie \n  La cellule\t", max_chars=100) == "Biologie La cellule"


def test_a_face_keeps_its_lines_and_its_indentation() -> None:
    assert (
        clean_text("\n- un\r\n  - deux\r- trois  \n\n", max_chars=100) == "- un\n  - deux\n- trois"
    )


def test_characters_that_cannot_be_seen_are_removed() -> None:
    assert clean_text("a\x00b\x1b\tc", max_chars=100) == "ab\tc"


def test_markup_is_kept_as_typed() -> None:
    text = "<script>alert(1)</script> **gras** {{c1::ATP}}"

    assert clean_text(text, max_chars=100) == text


@pytest.mark.parametrize("clean", [clean_line, clean_text])
@pytest.mark.parametrize("text", ["", "   ", "\n\t\n", "\x00"])
def test_nothing_to_read_is_refused(clean, text: str) -> None:
    with pytest.raises(TextRefused) as refusal:
        clean(text, max_chars=100)

    assert refusal.value.problem is TextProblem.EMPTY


@pytest.mark.parametrize("clean", [clean_line, clean_text])
def test_the_limit_is_counted_after_cleaning(clean) -> None:
    assert clean(" éééé ", max_chars=4) == "éééé"
    with pytest.raises(TextRefused) as refusal:
        clean("ééééé", max_chars=4)

    assert refusal.value.problem is TextProblem.TOO_LONG
