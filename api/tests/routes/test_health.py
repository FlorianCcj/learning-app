from pathlib import Path

from fastapi.testclient import TestClient

from learning_app_api.main import create_app


def test_answers_200_when_all_is_well(client: TestClient) -> None:
    response = client.get("/api/health")

    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_answers_503_with_a_code_and_no_detail(make_settings, tmp_path: Path) -> None:
    settings = make_settings(database_url=f"sqlite:///{tmp_path}/missing/test.db")
    response = TestClient(create_app(settings)).get("/api/health")

    assert (response.status_code, response.json()) == (503, {"status": "database_unavailable"})
