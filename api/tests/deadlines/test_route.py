"""Only the scheduler starts the daily run (D-142)."""

import pytest

from learning_app_api.services.deadlines import STEPS

SECRET = "a-secret-for-this-test"  # noqa: S105


def test_runs_with_the_secret(make_client) -> None:
    client = make_client(cron_secret=SECRET)
    response = client.get("/api/internal/deadlines", headers={"Authorization": f"Bearer {SECRET}"})

    assert (response.status_code, response.json()) == (200, dict.fromkeys(STEPS, 0))


@pytest.mark.parametrize("header", [None, "", "Bearer ", "Bearer wrong", SECRET, "Bearer é"])
def test_refuses_anyone_else(make_client, header: str | None) -> None:
    headers = {} if header is None else {"Authorization": header.encode()}
    response = make_client(cron_secret=SECRET).get("/api/internal/deadlines", headers=headers)

    assert (response.status_code, response.json()) == (401, {"detail": "scheduler_only"})


@pytest.mark.parametrize("header", [None, "Bearer ", "Bearer None"])
def test_refuses_everyone_when_no_secret_is_set(make_client, header: str | None) -> None:
    headers = {} if header is None else {"Authorization": header}

    assert make_client().get("/api/internal/deadlines", headers=headers).status_code == 401


def test_is_not_in_the_contract(client) -> None:
    assert not [
        path for path in client.get("/api/openapi.json").json()["paths"] if "internal" in path
    ]
