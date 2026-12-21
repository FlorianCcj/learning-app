"""Puts the app together. `asgi.py` is what a server runs."""

from fastapi import FastAPI

from learning_app_api import routes
from learning_app_api.auth.headers import security_headers
from learning_app_api.auth.limits import not_too_many
from learning_app_api.auth.origin import same_origin_only
from learning_app_api.config import Settings
from learning_app_api.deadlines import route as deadlines
from learning_app_api.routes import errors
from learning_app_api.services.context import Context

PREFIX = "/api"  # the site and the API share one address (D-143)


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        title="Learning App API",
        version=settings.app_version,
        openapi_url=f"{PREFIX}/openapi.json",
        # Its page loads scripts from another site: handy to develop, unwanted in production.
        docs_url=None if settings.app_env == "production" else f"{PREFIX}/docs",
        redoc_url=None,
        swagger_ui_oauth2_redirect_url=None,
    )
    app.state.context = Context.open(settings)
    # The last one added runs first: a request from another site is not even counted.
    app.middleware("http")(not_too_many)
    app.middleware("http")(same_origin_only)
    # Added last, so it runs first and covers every answer, refusals included.
    app.middleware("http")(security_headers)
    errors.install(app)
    app.include_router(routes.router, prefix=PREFIX)
    app.include_router(deadlines.router, prefix=PREFIX)
    return app
