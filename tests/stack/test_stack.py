"""Checks on the real Docker stack: it answers, it is hardened, it tells its version.

Run with `make test-stack`, which builds and starts the stack under its own project name
and ports, then removes it.
"""

import json
import os
import re
import secrets
import subprocess

import httpx
import pytest

PROJECT = os.environ["STACK_PROJECT"]
VERSION = os.environ["APP_VERSION"]
COMMIT = os.environ["APP_COMMIT"]
API = f"http://localhost:{os.environ['API_PORT']}"
WEB = f"http://localhost:{os.environ['WEB_PORT']}"
SERVICES = ["migrate", "api", "web"]
RUNNING = ["api", "web"]


def docker(*args: str) -> str:
    return subprocess.run(  # noqa: S603 - fixed command, no outside input
        ["docker", *args],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def container(service: str) -> str:
    return docker("compose", "-p", PROJECT, "ps", "-aq", service)


@pytest.fixture(scope="module")
def home() -> httpx.Response:
    return httpx.get(WEB)


def test_api_and_site_answer(home: httpx.Response) -> None:
    assert home.status_code == 200
    assert httpx.get(f"{API}/api/openapi.json").status_code == 200


def test_database_is_up_to_date() -> None:
    assert docker("inspect", "-f", "{{.State.ExitCode}}", container("migrate")) == "0"
    assert httpx.get(f"{API}/api/health").json() == {"status": "ok"}


def test_daily_run_is_closed_to_visitors() -> None:
    assert httpx.get(f"{API}/api/internal/deadlines").status_code == 401


def test_api_refuses_to_start_in_production_with_these_settings() -> None:
    image = json.loads(docker("inspect", container("api")))[0]
    settings = [f"--env={pair}" for pair in image["Config"]["Env"] if "=" in pair]
    refused = subprocess.run(  # noqa: S603 - fixed command, no outside input
        ["docker", "run", "--rm", *settings, "--env=APP_ENV=production", image["Image"]],  # noqa: S607
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert refused.returncode != 0
    assert "AUTH_MODE must be password in production" in refused.stderr


@pytest.mark.parametrize("service", RUNNING)
def test_container_does_not_run_as_root(service: str) -> None:
    assert docker("exec", container(service), "id", "-u") != "0"


@pytest.mark.parametrize("service", SERVICES)
def test_container_cannot_gain_privileges(service: str) -> None:
    host_config = json.loads(docker("inspect", container(service)))[0]["HostConfig"]

    assert host_config["CapDrop"] == ["ALL"]
    assert "no-new-privileges:true" in host_config["SecurityOpt"]


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("content-security-policy", "default-src 'self'"),
        ("content-security-policy", "object-src 'none'"),
        ("content-security-policy", "frame-ancestors 'none'"),
        ("x-content-type-options", "nosniff"),
        ("referrer-policy", "same-origin"),
        ("permissions-policy", "camera=()"),
    ],
)
def test_site_sends_security_headers(home: httpx.Response, header: str, expected: str) -> None:
    assert expected in home.headers.get(header, "")


def script_policy(page: httpx.Response) -> str:
    policy = page.headers["content-security-policy"].split("; ")
    return next(rule for rule in policy if rule.startswith("script-src"))


def nonce(page: httpx.Response) -> str:
    return re.search(r"'nonce-([^']+)'", script_policy(page)).group(1)


def test_only_scripts_of_the_page_can_run(home: httpx.Response) -> None:
    scripts = re.findall(r"<script\b[^>]*>", home.text)

    assert "unsafe" not in script_policy(home)
    assert len(scripts) > 1
    assert [script for script in scripts if f'nonce="{nonce(home)}"' not in script] == []


def test_each_page_has_its_own_nonce(home: httpx.Response) -> None:
    assert nonce(httpx.get(WEB)) != nonce(home)


def test_a_visitor_cannot_choose_the_nonce() -> None:
    # A value found nowhere else: an ordinary word can be in the texts sent with the page.
    chosen = f"n{secrets.token_hex(12)}"
    page = httpx.get(WEB, headers={"x-nonce": chosen, "content-security-policy": "x"})

    assert chosen not in page.text
    assert nonce(page) != chosen


@pytest.mark.parametrize("path", ["/", "/missing"])
@pytest.mark.parametrize("header", ["purpose", "next-router-prefetch"])
def test_a_page_loaded_in_advance_is_protected_too(path: str, header: str) -> None:
    page = httpx.get(f"{WEB}{path}", headers={header: "prefetch"})

    assert "unsafe" not in script_policy(page)


def test_site_and_api_share_one_address() -> None:
    version = httpx.get(f"{WEB}/api/version?ignored=1")

    assert version.json() == {"version": VERSION, "commit": COMMIT}
    assert version.headers["content-security-policy"].startswith("default-src 'none'")
    assert version.headers["x-content-type-options"] == "nosniff"
    assert httpx.get(f"{WEB}/api/missing").json() == {"detail": "Not Found"}
    assert httpx.get(f"{WEB}/api/internal/deadlines").status_code == 401


@pytest.mark.parametrize(
    ("browser", "chosen", "expected"),
    [("fr-FR,fr;q=0.9", None, "fr"), ("de-DE", None, "en"), ("fr-FR", "en", "en")],
)
def test_site_speaks_the_language_of_the_browser_or_the_chosen_one(
    browser: str, chosen: str | None, expected: str
) -> None:
    cookies = {"locale": chosen} if chosen else {}
    page = httpx.get(WEB, headers={"accept-language": browser}, cookies=cookies)

    assert f'<html lang="{expected}"' in page.text


def test_working_pages_are_not_in_production() -> None:
    assert httpx.get(f"{WEB}/design").status_code == 404


def test_site_does_not_name_its_framework(home: httpx.Response) -> None:
    assert "x-powered-by" not in home.headers


@pytest.mark.parametrize("service", SERVICES)
def test_image_carries_version_and_commit(service: str) -> None:
    config = json.loads(docker("inspect", container(service)))[0]["Config"]
    labels = config["Labels"]

    assert config["Image"].endswith(f":{VERSION}")
    assert labels["org.opencontainers.image.version"] == VERSION
    assert labels["org.opencontainers.image.revision"] == COMMIT
    assert labels["org.opencontainers.image.created"]


def test_api_and_site_show_the_same_version() -> None:
    assert httpx.get(f"{API}/api/version").json() == {"version": VERSION, "commit": COMMIT}
    settings = httpx.get(f"{WEB}/me/settings").text
    assert VERSION in settings
    assert COMMIT in settings
