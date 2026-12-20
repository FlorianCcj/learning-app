from enum import StrEnum

from sqlalchemy.exc import SQLAlchemyError

from learning_app_api.services.context import Context
from learning_app_api.store.migrate import current_revision, expected_revision


class Health(StrEnum):
    OK = "ok"
    DATABASE_OUTDATED = "database_outdated"
    DATABASE_UNAVAILABLE = "database_unavailable"


def check_health(context: Context) -> Health:
    try:
        with context.database.read() as session:
            current = current_revision(session)
    except SQLAlchemyError:
        return Health.DATABASE_UNAVAILABLE
    return Health.OK if current == expected_revision() else Health.DATABASE_OUTDATED
