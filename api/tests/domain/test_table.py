import time
from dataclasses import replace

import pytest

from learning_app_api.domain.imports.reading import Limits, Reason
from learning_app_api.domain.imports.table import read_table

LIMITS = Limits(name_chars=100, card_chars=50)
EXAMPLE = """#separator:Semicolon
#html:false
#deck:Capitales d'Europe
#public tags:Géographie, 2nde
#deck labels:à compléter
#tags column:3
Capitale de l'Italie ?;Rome;europe sud
Cite 2 villes de Suisse.;"Berne
Genève";europe
"""


def read(text: str, **options):
    return read_table(text, limits=LIMITS, **options)


def faces(reading) -> list[tuple[str, str]]:
    return [(card.front, card.back) for card in reading.cards]


def notes(reading) -> list[tuple[str, int]]:
    return [(note.reason, note.line) for note in reading.notes]


def test_the_example_of_the_specification() -> None:
    reading = read(EXAMPLE)

    assert (reading.deck_name, reading.separator) == ("Capitales d'Europe", ";")
    assert faces(reading) == [
        ("Capitale de l'Italie ?", "Rome"),
        ("Cite 2 villes de Suisse.", "Berne\nGenève"),
    ]
    assert [card.line for card in reading.cards] == [7, 8]
    assert notes(reading) == []
    assert reading.public_tags == ["Géographie", "2nde"]
    assert reading.deck_labels == ["à compléter"]
    assert [card.labels for card in reading.cards] == [("europe", "sud"), ("europe",)]


@pytest.mark.parametrize("separator", [";", ",", "\t"])
@pytest.mark.parametrize("end", ["\n", "\r\n", "\r"])
def test_without_headers_the_separator_is_detected(separator, end) -> None:
    reading = read(end.join([f"la cellule{separator}the cell", f"le noyau{separator}nucleus"]))

    assert reading.separator == separator
    assert faces(reading) == [("la cellule", "the cell"), ("le noyau", "nucleus")]
    assert (reading.deck_name, reading.notes) == (None, [])


def test_commas_in_sentences_do_not_mislead_the_detection() -> None:
    assert read("Oui, non, si;a, b\nLui, elle;c, d\n").separator == ";"


def test_the_choice_of_the_person_wins() -> None:
    assert faces(read("#separator:Comma\na,b;c\n", separator=";")) == [("a,b", "c")]


@pytest.mark.parametrize(
    ("value", "separator"), [("Comma", ","), ("TAB", "\t"), ("|", "|"), ("semicolon ", ";")]
)
def test_the_separator_of_the_file(value, separator) -> None:
    assert read(f"#separator:{value}\na{separator}b\n").separator == separator


@pytest.mark.parametrize("value", ["", "Virgule", '"', "a", ";;"])
def test_an_unusable_separator_is_reported_then_detected(value) -> None:
    reading = read(f"#separator:{value}\na;b\n")

    assert (reading.separator, faces(reading)) == (";", [("a", "b")])
    assert notes(reading) == [(Reason.HEADER_INVALID, 1)]


def test_each_refused_line_says_why() -> None:
    long = "x" * 51
    reading = read(f"a;b\n;verso\nrecto;\nseul\n\n{long};b\na;{long}\n#note;b\nc;d\n")

    assert faces(reading) == [("a", "b"), ("c", "d")]
    assert notes(reading) == [
        (Reason.FRONT_EMPTY, 2),
        (Reason.BACK_EMPTY, 3),
        (Reason.BACK_EMPTY, 4),
        (Reason.FRONT_TOO_LONG, 6),
        (Reason.BACK_TOO_LONG, 7),
        (Reason.COMMENT_LINE, 8),
    ]
    assert len(reading.notes[3].text) <= 80


def test_a_forgotten_quote_does_not_swallow_the_rest() -> None:
    reading = read('a;b\nc;"d\ne;f\ng;h\n')

    assert faces(reading) == [("a", "b"), ("e", "f"), ("g", "h")]
    assert notes(reading) == [(Reason.LINE_UNREADABLE, 2)]


def test_a_question_that_starts_with_a_hash_goes_in_quotes() -> None:
    assert faces(read('a;b\n"#include";directive\n')) == [("a", "b"), ("#include", "directive")]


def test_an_unknown_or_repeated_key_never_stops_the_import() -> None:
    reading = read("#Deck: Bio \n#deck:Autre\n#couleur:rouge\n#columns:a;b\n#seul\na;b\n")

    assert (reading.deck_name, faces(reading)) == ("Bio", [("a", "b")])
    assert notes(reading) == [
        (Reason.HEADER_INVALID, 2),
        (Reason.HEADER_UNKNOWN, 3),
        (Reason.HEADER_UNKNOWN, 4),
        (Reason.COMMENT_LINE, 5),
    ]


def test_columns_that_are_not_faces_are_put_aside() -> None:
    reading = read("#guid column:1\n#tags column:2\nid;bio;recto;verso;reste\n")

    assert faces(reading) == [("recto", "verso")]
    assert reading.cards[0].labels == ("bio",)
    assert notes(reading) == [
        (Reason.COLUMN_NOT_IMPORTED, 1),
        (Reason.COLUMN_NOT_IMPORTED, 3),
    ]


@pytest.mark.parametrize("column", ["0", "4", "trois", "-1", "9" * 5000, "²"])
def test_a_column_that_does_not_exist(column) -> None:
    reading = read(f"#tags column:{column}\na;b\n")

    assert faces(reading) == [("a", "b")]
    assert notes(reading) == [(Reason.HEADER_INVALID, 1)]


def test_html_is_converted_only_when_the_file_says_so() -> None:
    line = "<b>Gène</b><script>alert(1)</script>;<div>a</div><div>b</div>\n"

    assert faces(read("#html:true\n" + line)) == [("**Gène**", "a\n\nb")]
    assert faces(read(line))[0][0].startswith("<b>Gène</b><script>")
    assert notes(read("#html:oui\n" + line)) == [(Reason.HEADER_INVALID, 1)]


@pytest.mark.parametrize("text", ["", "\n\n", "#deck:Bio", "juste une phrase"])
def test_a_file_without_any_card(text) -> None:
    assert read(text).cards == []


def test_hostile_files_take_a_reasonable_time() -> None:
    read('"a\n' * 100_000)
    read('""";\n' * 100_000)
    read("a" * 1_000_000)


def test_labels_that_cannot_be_used_are_reported() -> None:
    long = "x" * 51
    reading = read(
        f"#tags:bio Bio {long}\n#public tags:a,b,c,d,e,f,{long}\n#tags column:3\na;b;{long} ok\n"
    )

    assert reading.labels == ["bio"]
    assert reading.public_tags == ["a", "b", "c", "d", "e"]
    assert reading.cards[0].labels == ("ok",)
    assert notes(reading) == [
        (Reason.LABEL_TOO_LONG, 1),
        (Reason.PUBLIC_TAG_LIMIT, 2),
        (Reason.PUBLIC_TAG_LIMIT, 2),
        (Reason.LABEL_TOO_LONG, 4),
    ]


@pytest.mark.parametrize("line", ['x","', 'x,"', '"', '"a"b', 'x,"" ,"'])
def test_a_malformed_file_takes_a_time_in_proportion(line: str) -> None:
    """#45: a quote that nothing closes is not looked for again from every line."""
    start = time.perf_counter()
    read("\n".join([line] * 20_000))
    assert time.perf_counter() - start < 3


def test_after_a_wrong_row_the_next_ones_are_read_as_before() -> None:
    """#45: a row that spans lines is still read after one whose quote is forgotten."""
    reading = read('a;"b\nc;"d\ne"\nf;"g\nh;i\n')

    assert faces(reading) == [("c", "d\ne"), ("h", "i")]
    assert notes(reading) == [(Reason.LINE_UNREADABLE, 1), (Reason.LINE_UNREADABLE, 4)]


def test_a_very_long_cell_is_said_too_long() -> None:
    """#45: beyond what Python's reader takes by default, 131,072 characters."""
    reading = read('a;"' + "b" * 200_000 + '"\nc;d\n')

    assert faces(reading) == [("c", "d")]
    assert notes(reading) == [(Reason.BACK_TOO_LONG, 1)]


def test_a_card_keeps_its_first_labels() -> None:
    """#50: the report says which cards had more."""
    limits = replace(LIMITS, labels=2)
    reading = read_table("#tags:x y z\n#tags column:3\na;b;un deux trois\nc;d;un\n", limits=limits)

    assert [card.labels for card in reading.cards] == [("un", "deux"), ("un",)]
    assert reading.labels == ["x", "y"]
    assert notes(reading) == [(Reason.LABEL_LIMIT, 1), (Reason.LABEL_LIMIT, 3)]
