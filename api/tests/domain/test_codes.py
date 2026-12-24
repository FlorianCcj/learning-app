import secrets

from learning_app_api.domain.codes import (
    ALPHABET,
    GROUP_LENGTH,
    RECOVERY_LENGTH,
    new_code,
    read_code,
    shown,
)


def test_a_code_is_short_and_hard_to_guess() -> None:
    codes = {new_code(secrets.choice, GROUP_LENGTH) for _ in range(200)}
    assert len(codes) == 200
    assert all(len(code) == GROUP_LENGTH and set(code) <= set(ALPHABET) for code in codes)
    assert len(ALPHABET) ** GROUP_LENGTH > 800_000_000_000
    assert not set("0O1IL") & set(ALPHABET)


def test_what_is_typed_in_class_is_read() -> None:
    assert read_code(" abcd-efgh ", GROUP_LENGTH) == "ABCDEFGH"
    assert read_code("ABCD EFGH", GROUP_LENGTH) == "ABCDEFGH"
    assert shown("ABCDEFGH") == "ABCD-EFGH"
    for wrong in ("", "ABCDEFG", "ABCDEFGHJ", "ABCD-EFG0", "ABCD/EFGH"):
        assert read_code(wrong, GROUP_LENGTH) is None


def test_a_recovery_code_is_longer_and_read_the_same_way() -> None:
    """s48. It opens an account by itself: about 79 bits (D-165)."""
    code = new_code(secrets.choice, RECOVERY_LENGTH)
    assert (len(code), len(ALPHABET) ** RECOVERY_LENGTH > 2**79) == (16, True)

    assert shown("ABCDEFGHJKMNPQRS") == "ABCD-EFGH-JKMN-PQRS"
    for typed in ("abcd-efgh-jkmn-pqrs", " ABCD EFGH\tJKMN PQRS ", "abcdefghjkmnpqrs"):
        assert read_code(typed, RECOVERY_LENGTH) == "ABCDEFGHJKMNPQRS"
    # The code of a group is not one, nor the other way round.
    for wrong in ("ABCD-EFGH", "ABCD-EFGH-JKMN-PQR", "ABCD-EFGH-JKMN-PQR0", "é" * 16):
        assert read_code(wrong, RECOVERY_LENGTH) is None
    assert read_code("ABCD-EFGH-JKMN-PQRS", GROUP_LENGTH) is None
