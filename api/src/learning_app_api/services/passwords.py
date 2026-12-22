"""The fingerprint of a password: the only thing the database keeps of it (D-164)."""


def hash_password(password: str) -> str:
    return ""


def matches(password: str, stored: str | None) -> bool:
    return False
