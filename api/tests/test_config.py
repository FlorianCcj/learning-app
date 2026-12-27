"""The app refuses to start with a setting that opens a hole (D-85, TAD section 9)."""

import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from learning_app_api.config import INSTALL_CODE_MAX_CHARS, NAME_MAX_CHARS, Settings

REPOSITORY = Path(__file__).parents[2]
PRIVATE = "x" * 40
OTHER = "y" * 40
PRODUCTION = {
    "app_env": "production",
    "auth_mode": "password",
    "public_url": "https://example.org",
    "database_url": "libsql://example.org",
    "session_secret": PRIVATE,
    "cron_secret": OTHER,
    "client_ip_header": "x-vercel-forwarded-for",
}


def test_starts_in_production_with_safe_settings(make_settings) -> None:
    assert make_settings(**PRODUCTION).app_env == "production"


def test_is_in_production_with_a_password_unless_told_otherwise(make_settings) -> None:
    assert Settings.model_fields["app_env"].default == "production"
    assert Settings.model_fields["auth_mode"].default == "password"


@pytest.mark.parametrize(
    ("change", "named"),
    [
        ({"auth_mode": "mock"}, "AUTH_MODE"),
        ({"auth_mode": "off"}, "AUTH_MODE"),
        # Without its secret: the message names it, whatever else is refused.
        ({"auth_mode": "google", "google_client_id": "id"}, "GOOGLE_CLIENT_SECRET"),
        ({"public_url": "http://example.org"}, "PUBLIC_URL"),
        ({"database_url": "http://example.org"}, "DATABASE_URL"),
        ({"session_secret": None}, "SESSION_SECRET"),
        ({"session_secret": "short"}, "SESSION_SECRET"),
        ({"session_secret": "local-only-" + PRIVATE}, "SESSION_SECRET"),
        ({"cron_secret": None}, "CRON_SECRET"),
        ({"cron_secret": "local-only-" + PRIVATE}, "CRON_SECRET"),
        ({"client_ip_header": None}, "CLIENT_IP_HEADER"),
        # #56: whoever learns one would have both.
        ({"cron_secret": PRIVATE}, "CRON_SECRET"),
        ({"install_code": "local-only-" + PRIVATE}, "INSTALL_CODE"),
        ({"install_code": PRIVATE}, "INSTALL_CODE"),
        ({"install_code": OTHER}, "INSTALL_CODE"),
    ],
)
def test_refuses_to_start_in_production(make_settings, change, named) -> None:
    with pytest.raises(ValidationError, match=named):
        make_settings(**PRODUCTION | change)


@pytest.mark.parametrize(
    "change",
    [
        {"account_deletion_days": 1, "backup_days": 2},
        {"review_log_days": 10, "offline_rating_max_days": 11},
        {"day_start_hour_utc": 24},
        {"app_env": "prod"},
        {"auth_mode": "google"},
        {"database_url": "postgresql://example.org"},
        # Past the greatest name that a route reads.
        {"pseudonym_max_chars": NAME_MAX_CHARS + 1},
        {"deck_name_max_chars": NAME_MAX_CHARS + 1},
        {"label_name_max_chars": NAME_MAX_CHARS + 1},
        {"public_tag_max_chars": NAME_MAX_CHARS + 1},
        # The same for a code: nobody could type it.
        {"install_code": "x" * (INSTALL_CODE_MAX_CHARS + 1)},
        # Two recovery codes at least, twenty at most.
        {"recovery_codes": 1},
        {"recovery_codes": 21},
    ],
)
def test_refuses_contradictions_even_in_development(make_settings, change) -> None:
    with pytest.raises(ValidationError):
        make_settings(**change)


def test_a_refusal_does_not_print_secrets(make_settings) -> None:
    with pytest.raises(ValidationError) as refusal:
        make_settings(**PRODUCTION | {"auth_mode": "mock", "session_secret": "my-own-secret"})

    assert "my-own-secret" not in str(refusal.value)


def test_an_empty_variable_counts_as_missing(make_settings, monkeypatch) -> None:
    monkeypatch.setenv("APP_VERSION", "")

    assert make_settings().app_version == "dev"


@pytest.mark.parametrize("name", [name.upper() for name in Settings.model_fields])
def test_every_setting_is_documented_and_passed_to_the_container(name: str) -> None:
    example = (REPOSITORY / ".env.example").read_text()
    compose = (REPOSITORY / "docker-compose.yml").read_text()

    assert re.search(rf"^(# )?{name}=", example, re.MULTILINE)
    assert name in compose


@pytest.mark.parametrize(
    "online",
    [
        {"public_url": "https://example.org"},
        {"vercel": True},
        # #55: the database of the real users, from this machine.
        {"database_url": "libsql://example.turso.io"},
        {"database_url": "https://example.turso.io"},
        {"database_url": "http://example.org"},
        {"database_url": "http://[2001:db8::1]:8080"},
    ],
)
def test_development_is_refused_once_online(make_settings, online) -> None:
    """#34: a development mode online would open the fake Google login to anyone (D-85)."""
    with pytest.raises(ValidationError, match="APP_ENV"):
        make_settings(app_env="development", auth_mode="mock", **online)


@pytest.mark.parametrize(
    "url",
    ["http://localhost:3000", "http://127.0.0.1:8000", "http://app.localhost", "http://a.test"],
)
def test_development_stays_on_this_machine(make_settings, url: str) -> None:
    assert make_settings(app_env="development", auth_mode="mock", public_url=url).app_env


@pytest.mark.parametrize(
    "url",
    [
        "sqlite:///dev.db",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://database:8080",
        "http://host.docker.internal:8080",
    ],
)
def test_development_uses_a_database_of_this_machine(make_settings, url: str) -> None:
    """#55: a file, or the test server of `make test-turso`."""
    assert make_settings(app_env="development", database_url=url).database_url == url
