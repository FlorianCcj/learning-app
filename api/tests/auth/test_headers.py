"""#29: the API sends its own security headers. On Vercel, it answers without the site in front."""

from pathlib import Path

from tests.test_config import PRODUCTION

from learning_app_api.main import PREFIX


def test_every_answer_carries_the_security_headers(client) -> None:
    answer = client.get(f"{PREFIX}/version")

    assert answer.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"
    assert answer.headers["x-content-type-options"] == "nosniff"
    assert answer.headers["referrer-policy"] == "same-origin"
    assert "strict-transport-security" not in answer.headers


def test_a_refusal_carries_them_too(client) -> None:
    answer = client.get(f"{PREFIX}/missing")

    assert answer.status_code == 404
    assert answer.headers["x-content-type-options"] == "nosniff"


def test_in_production_the_browser_keeps_to_https(make_client, tmp_path: Path) -> None:
    # A file of its own: a shared test server is in http, which production refuses.
    production = PRODUCTION | {"database_url": f"sqlite:///{tmp_path / 'production.db'}"}
    answer = make_client(**production).get(f"{PREFIX}/version")

    assert answer.headers["strict-transport-security"] == "max-age=63072000; includeSubDomains"


def test_the_documentation_page_keeps_its_scripts(client) -> None:
    """Development only: its page loads scripts from another site."""
    assert "content-security-policy" not in client.get(f"{PREFIX}/docs").headers
