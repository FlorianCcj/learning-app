import pytest

from learning_app_api.domain.imports.encoding import UnknownEncoding, decode

TEXT = "l'été;summer\nla forêt;the forest\nça;that\nNoël;Christmas\n"


@pytest.mark.parametrize(
    ("encoding", "converted"),
    [
        ("utf-8", False),
        ("utf-8-sig", False),
        ("cp1252", True),
        ("utf-16", True),
        ("mac_roman", True),
    ],
)
def test_accents_survive(encoding, converted) -> None:
    assert decode(TEXT.encode(encoding)) == (TEXT, converted)


@pytest.mark.parametrize(
    "content", [b"%PDF-1.7\n" + bytes(range(256)) * 2, b"\x89PNG\r\n\x1a\n" + bytes(range(256))]
)
def test_what_is_not_text_is_refused(content) -> None:
    with pytest.raises(UnknownEncoding):
        decode(content)
