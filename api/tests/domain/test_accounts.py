import pytest

from learning_app_api.domain.accounts import clean_email, clean_pseudonym, pseudonym_key


@pytest.mark.parametrize(
    ("typed", "kept"),
    [
        ("@alice_d", "alice_d"),
        ("  Élodie.K ", "Élodie.K"),
        ("ab", None),
        ("x" * 31, None),
        ("deux mots", None),
        ("<b>bob</b>", None),
        ("аlice", None),  # noqa: RUF001 - a Cyrillic letter that looks like an `a`
        ("", None),
    ],
)
def test_what_can_be_a_pseudonym(typed: str, kept: str | None) -> None:
    assert clean_pseudonym(typed, max_chars=30) == kept


def test_two_that_look_the_same_are_the_same() -> None:
    assert pseudonym_key("@Élodie") == pseudonym_key("elodie")


def test_an_address_is_compared_without_capitals() -> None:
    assert clean_email(" Nina@Example.com ") == "nina@example.com"
