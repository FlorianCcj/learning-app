"""The fingerprint of a password: the only thing the database keeps of it (D-164).

Slow on purpose, so never inside `database.write()`: everyone would wait for it.
"""

import secrets
from base64 import b64encode

from cryptography.exceptions import InvalidKey
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

from learning_app_api.domain.accounts import PasswordRefused, normal_password

# One of the minimums that OWASP advises. Each fingerprint carries its own: raising them here does
# not lose the older ones.
MEMORY_KIB = 19 * 1024
PASSES = 2
LANES = 1
SALT_BYTES = 16
LENGTH = 32


def hash_password(password: str) -> str:
    made = Argon2id(
        salt=secrets.token_bytes(SALT_BYTES),
        length=LENGTH,
        iterations=PASSES,
        lanes=LANES,
        memory_cost=MEMORY_KIB,
    )
    return made.derive_phc_encoded(_bytes(password))


def matches(password: str, stored: str | None) -> bool:
    """Without a fingerprint, the same computation takes place: the time to answer would tell which
    accounts exist (D-159). Too long to be a password, it is refused before, for everyone."""
    try:
        typed = _bytes(password)
    except PasswordRefused:
        return False
    try:
        Argon2id.verify_phc_encoded(typed, stored or NOBODY)
    except InvalidKey:
        return False
    return stored is not None


def _bytes(password: str) -> bytes:
    # surrogatepass: half a character, which only a program can send, is not a crash.
    return normal_password(password).encode(errors="surrogatepass")


def _encoded(size: int) -> str:
    return b64encode(bytes(size)).decode().rstrip("=")


# The fingerprint of no password, at the same cost.
NOBODY = (
    f"$argon2id$v=19$m={MEMORY_KIB},t={PASSES},p={LANES}${_encoded(SALT_BYTES)}${_encoded(LENGTH)}"
)
