"""s46, AC2: in production, a password is the only way in (D-159, CA-61)."""

import pytest
from pydantic import ValidationError

from learning_app_api.config import Settings

# Safe for everything but the sign-in, and nothing about Google.
PRODUCTION = {
    "app_env": "production",
    "public_url": "https://example.org",
    "database_url": "libsql://example.org",
    "session_secret": "x" * 40,
    "cron_secret": "y" * 40,
    "client_ip_header": "x-vercel-forwarded-for",
}
GOOGLE = {"google_client_id": "id", "google_client_secret": "secret"}


@pytest.fixture(autouse=True)
def no_variable_of_this_machine(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)


def why_refused(**settings: object) -> str:
    """Empty when the app starts."""
    try:
        Settings(**settings)
    except ValidationError as refusal:
        return str(refusal)
    return ""


def test_ac2_production_refuses_any_other_mode_and_says_why() -> None:
    refusals = {
        mode: why_refused(**PRODUCTION, **GOOGLE, auth_mode=mode)
        for mode in ("off", "mock", "google")
    }

    assert [
        mode
        for mode, why in refusals.items()
        if "AUTH_MODE must be password in production" not in why
    ] == []
    assert why_refused(**PRODUCTION, auth_mode="password") == ""
