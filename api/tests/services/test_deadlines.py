from datetime import UTC, datetime

import pytest

from learning_app_api.services import deadlines
from learning_app_api.services.context import Context


def test_runs_each_step_and_says_how_much_it_did(
    context: Context, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(deadlines, "STEPS", {"trash": lambda *_: 3, "invitations": lambda *_: 0})

    assert deadlines.process_deadlines(context, now=datetime.now(UTC)) == {
        "trash": 3,
        "invitations": 0,
    }
