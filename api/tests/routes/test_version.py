"""The API says which version runs (D-122, CA-100)."""


def test_returns_version_and_commit(make_client) -> None:
    client = make_client(app_version="v1.2.3", app_commit="abc1234")

    assert client.get("/api/version").json() == {"version": "v1.2.3", "commit": "abc1234"}
    assert client.get("/api/openapi.json").json()["info"]["version"] == "v1.2.3"


def test_is_dev_without_build_information(client) -> None:
    assert client.get("/api/version").json() == {"version": "dev", "commit": None}
