from pathlib import Path

from sqlalchemy import text

from learning_app_api.services.context import Context
from learning_app_api.services.health import Health, check_health


def test_ok_when_the_database_is_up_to_date(context: Context) -> None:
    assert check_health(context) is Health.OK


def test_says_when_migrations_are_missing(make_settings, empty_database_url: str) -> None:
    context = Context.open(make_settings(database_url=empty_database_url))

    assert check_health(context) is Health.DATABASE_OUTDATED


def test_ok_when_the_app_was_put_back_to_its_previous_version(context: Context) -> None:
    with context.database.write() as session:
        session.execute(text("UPDATE alembic_version SET version_num = 'newer'"))

    assert check_health(context) is Health.OK


def test_says_when_the_database_does_not_answer(make_settings, tmp_path: Path) -> None:
    context = Context.open(make_settings(database_url=f"sqlite:///{tmp_path}/missing/test.db"))

    assert check_health(context) is Health.DATABASE_UNAVAILABLE
