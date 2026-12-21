import pytest

from learning_app_api.domain.cards.text import clean_line
from learning_app_api.services.context import Refused
from learning_app_api.services.text import accepted


def test_a_refused_text_becomes_a_code_with_its_limit() -> None:
    assert accepted(clean_line, "name", "  Analyse ", 20) == "Analyse"
    with pytest.raises(Refused) as too_long:
        accepted(clean_line, "name", "x" * 21, 20)
    assert (too_long.value.code, too_long.value.limit) == ("name_too_long", 20)
    with pytest.raises(Refused) as empty:
        accepted(clean_line, "name", "   ", 20)
    assert (empty.value.code, empty.value.limit) == ("name_empty", None)
