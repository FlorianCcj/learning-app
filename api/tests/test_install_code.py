"""s49, AC4: the install code of a production instance (D-161)."""

import pytest
from tests.test_password_mode import PRODUCTION, why_refused

from learning_app_api.config import Settings

# Made up for these tests.
LONG_ENOUGH = "an-install-code-for-these-tests!"
TOO_SHORT = LONG_ENOUGH[:-1]


def test_ac4_production_refuses_a_short_code_and_starts_without_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    assert (len(TOO_SHORT), len(LONG_ENOUGH)) == (31, 32)

    # In the environment, as for a real start: a setting that nobody reads is ignored.
    # The spaces around do not count.
    for too_short in (TOO_SHORT, f" {TOO_SHORT}\n"):
        monkeypatch.setenv("INSTALL_CODE", too_short)
        why = why_refused(**PRODUCTION)
        assert "INSTALL_CODE" in why
        assert TOO_SHORT not in why

    monkeypatch.setenv("INSTALL_CODE", LONG_ENOUGH)
    assert why_refused(**PRODUCTION) == ""
    assert Settings(**PRODUCTION).install_code.get_secret_value() == LONG_ENOUGH

    # Empty is what docker compose gives when nothing is set.
    monkeypatch.setenv("INSTALL_CODE", "")
    assert why_refused(**PRODUCTION) == ""
    monkeypatch.delenv("INSTALL_CODE")
    assert why_refused(**PRODUCTION) == ""
    assert Settings(**PRODUCTION).install_code is None
