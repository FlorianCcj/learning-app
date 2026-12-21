import secrets

from learning_app_api.domain.groups.codes import ALPHABET, LENGTH, new_code, read_code, shown


def test_a_code_is_short_and_hard_to_guess() -> None:
    codes = {new_code(secrets.choice) for _ in range(200)}
    assert len(codes) == 200
    assert all(len(code) == LENGTH and set(code) <= set(ALPHABET) for code in codes)
    assert len(ALPHABET) ** LENGTH > 800_000_000_000
    assert not set("0O1IL") & set(ALPHABET)


def test_what_is_typed_in_class_is_read() -> None:
    assert read_code(" abcd-efgh ") == "ABCDEFGH"
    assert read_code("ABCD EFGH") == "ABCDEFGH"
    assert shown("ABCDEFGH") == "ABCD-EFGH"
    for wrong in ("", "ABCDEFG", "ABCDEFGHJ", "ABCD-EFG0", "ABCD/EFGH"):
        assert read_code(wrong) is None
