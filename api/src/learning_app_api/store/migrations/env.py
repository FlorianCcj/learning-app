"""Run by Alembic. `migrate.py` gives the connection; `alembic revision` opens one."""

from alembic import context

from learning_app_api.config import Settings
from learning_app_api.store.engine import open_engine, writer
from learning_app_api.store.tables import Table


def run(connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=Table.metadata,
        render_as_batch=True,  # SQLite cannot change a column in place
    )
    context.run_migrations()


given = context.config.attributes.get("connection")
if given is not None:
    run(given)
else:
    settings = Settings()
    token = settings.database_auth_token
    with writer(
        open_engine(settings.database_url, token.get_secret_value() if token else None)
    ).begin() as opened:
        run(opened)
