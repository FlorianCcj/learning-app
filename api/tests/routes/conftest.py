import pytest


@pytest.fixture
def join(make_client):
    """A browser signed in as a new person."""

    def join(pseudonym: str, **settings: object):
        client = make_client(**settings)
        client.post("/api/auth/mock", json={"email": f"{pseudonym}@example.com"})
        account = {"age_declared": True, "pseudonym": pseudonym}
        assert client.post("/api/auth/account", json=account).status_code == 201
        return client

    return join
