import time

import pytest

from learning_app_api.domain.accounts import (
    clean_email,
    clean_pseudonym,
    looks_like_email,
    pseudonym_key,
)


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


@pytest.mark.parametrize(
    ("text", "is_one"),
    [
        (" nina@example.com ", True),
        ("a@b.c.d", True),
        ("nina", False),
        ("nina@example", False),
        ("nina@.com", False),
        ("nina@example.", False),
        ("@example.com", False),
        ("a@b@c.d", False),
        ("ni na@example.com", False),
        ("a@" + "." * 200_000 + "@", False),
        ("a@" + "b" * 300 + ".com", False),
    ],
)
def test_what_looks_like_an_address(text: str, is_one: bool) -> None:
    """#46: in a time in proportion to the length, and never longer than an address can be."""
    start = time.perf_counter()
    assert looks_like_email(text) is is_one
    assert time.perf_counter() - start < 1
