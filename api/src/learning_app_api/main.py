import os

from fastapi import FastAPI
from pydantic import BaseModel


class Version(BaseModel):
    """What is running. Set at build time from git (D-122); public, like the repository."""

    version: str
    commit: str | None


def read_version() -> Version:
    # An empty variable counts as missing: docker compose passes "" when nothing is set.
    return Version(
        version=os.environ.get("APP_VERSION") or "dev",
        commit=os.environ.get("APP_COMMIT") or None,
    )


def create_app() -> FastAPI:
    running = read_version()
    app = FastAPI(title="Learning App API", version=running.version)

    @app.get("/version")
    def get_version() -> Version:
        return running

    return app


app = create_app()
