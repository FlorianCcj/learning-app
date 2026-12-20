"""Prints the contract the site is built on (D-131). `make contract` saves it for the site."""

import json

from learning_app_api.config import Settings
from learning_app_api.main import create_app


def contract() -> str:
    # Nothing here starts or opens a database: these settings only satisfy the checks.
    settings = Settings(
        app_env="development",
        auth_mode="mock",
        public_url="http://localhost",
        database_url="sqlite:///unused.db",
        app_version="generated",
    )
    return json.dumps(create_app(settings).openapi(), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    print(contract())
