import pytest

from learning_app_api.domain.labels.names import clean_names, key_of, split_names


@pytest.mark.parametrize("name", ["Géographie", "geographie", "  GÉOGRAPHIE ", "Ge\u0301ographie"])
def test_same_name_whatever_the_spelling(name) -> None:
    assert key_of(name) == "geographie"


def test_names_are_separated_by_commas() -> None:
    assert split_names("Sécurité SI, 2nde,, ") == ["Sécurité SI", "2nde"]


def test_each_name_once_as_first_written() -> None:
    assert clean_names(["Maths", "maths", " ", "a,b", "x" * 6], max_chars=5) == (
        ["Maths", "a b"],
        ["x" * 6],
    )
