"""Turns the bytes of a text file into text (D-74)."""

from charset_normalizer import from_bytes

# What spreadsheets write when it is not UTF-8. With every known encoding as a candidate,
# short files are often mistaken for a Polish or a Chinese one.
CANDIDATES = ["cp1252", "mac_roman", "utf_16", "utf_16_le", "utf_16_be"]


class UnknownEncoding(ValueError):
    pass


def decode(content: bytes) -> tuple[str, bool]:
    """The text, and whether it had to be converted: the accents are then to be checked."""
    try:
        return content.decode("utf-8-sig"), False
    except UnicodeDecodeError:
        best = from_bytes(content, cp_isolation=CANDIDATES).best()
    if best is None:
        raise UnknownEncoding
    return str(best).removeprefix("\ufeff"), True
