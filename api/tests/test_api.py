"""The API starts, serves its contract and says which version runs (D-122, CA-100)."""

import pytest
from fastapi.testclient import TestClient

from learning_app_api.main import create_app


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("APP_VERSION", "v1.2.3")
    monkeypatch.setenv("APP_COMMIT", "abc1234")
    return TestClient(create_app())


def test_serves_the_openapi_contract(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Learning App API"


def test_version_route_returns_version_and_commit(client: TestClient) -> None:
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "v1.2.3", "commit": "abc1234"}


def test_contract_carries_the_same_version(client: TestClient) -> None:
    assert client.get("/openapi.json").json()["info"]["version"] == "v1.2.3"


@pytest.mark.parametrize("value", [None, ""])
def test_version_is_dev_without_build_information(
    monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    for name in ("APP_VERSION", "APP_COMMIT"):
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)

    response = TestClient(create_app()).get("/version")

    assert response.json() == {"version": "dev", "commit": None}
