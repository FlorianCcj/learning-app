from learning_app_api.domain.groups.invitees import Line, read_invitees


def lines(text: str, known=frozenset({"lea", "hugo"}), max_lines=200):
    return [
        (one.text, one.line) for one in read_invitees(text, set(known), max_lines=max_lines).found
    ]


def test_each_line_is_an_address_a_known_pseudonym_a_duplicate_or_unknown() -> None:
    text = "lea\n@Hugo, NINA@example.com ; nina@example.com\nléa\n???\n\n  \nincoNNu"
    assert lines(text) == [
        ("lea", Line.PSEUDONYM),
        ("@Hugo", Line.PSEUDONYM),
        ("NINA@example.com", Line.ADDRESS),
        ("nina@example.com", Line.DUPLICATE),
        ("léa", Line.DUPLICATE),
        ("???", Line.UNKNOWN),
        ("incoNNu", Line.UNKNOWN),
    ]


def test_an_address_is_never_checked_against_the_accounts() -> None:
    assert lines("nobody@example.com", known=set()) == [("nobody@example.com", Line.ADDRESS)]


def test_a_list_of_28_and_only_the_first_lines() -> None:
    text = "\n".join(f"eleve{i}@example.com" for i in range(28))
    found = read_invitees(text, set(), max_lines=200)
    assert len(found.valid) == 28
    assert len(read_invitees(text, set(), max_lines=5).found) == 5
