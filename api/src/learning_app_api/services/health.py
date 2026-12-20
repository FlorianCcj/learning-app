from enum import StrEnum

from sqlalchemy.exc import SQLAlchemyError

from learning_app_api.services.context import Context
from learning_app_api.store.migrate import current_revision, is_usable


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
    return Health.OK if is_usable(current) else Health.DATABASE_OUTDATED
