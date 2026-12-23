"""Guards on the whole contract: they also cover the routes that do not exist yet."""

from collections.abc import Iterator

import pytest
from fastapi import APIRouter
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute, iter_route_contexts
from fastapi.testclient import TestClient

from learning_app_api.auth.access import ACCESS_RULES
from learning_app_api.main import PREFIX

# Another person is shown by their pseudonym (D-60). An exception (D-64, D-66, D-96) is
# written here as "Model.field", with its decision.
PERSONAL_FIELDS = {"email", "first_name", "last_name", "full_name", "google_id"}
# Never answered, to anyone (D-159), but for the codes that a person is given (D-160).
SECRET_FIELDS = {
    "password",
    "password_hash",
    "current_password",
    "new_password",
    "recovery_code",
    "recovery_codes",
    "install_code",
}
WATCHED = PERSONAL_FIELDS | SECRET_FIELDS
ALLOWED: set[str] = {
    # One's own, given to nobody else (D-63).
    "Pending.email",
    "ProfileAnswer.email",
    "ProfileAnswer.first_name",
    "ProfileAnswer.last_name",
    # Sent by the person, never answered.
    "MockPerson.email",
    "NewAccount.first_name",
    "NewAccount.last_name",
    "NewProfile.first_name",
    "NewProfile.last_name",
    "SignUp.email",
    "SignUp.password",
    "SignIn.password",
    "NewPassword.current_password",
    "NewPassword.new_password",
    "Recovery.recovery_code",
    "Recovery.new_password",
    "TypedAgain.current_password",
    "NewAdministrator.install_code",
    # One's own, when they are new, or after one's password (D-160).
    "SignedInWithCodes.recovery_codes",
    "RecoveryCodesAnswer.recovery_codes",
}


def calls(dependant: Dependant) -> Iterator[object]:
    yield dependant.call
    for inner in dependant.dependencies:
        yield from calls(inner)


# Served by FastAPI itself.
DOCUMENTATION = {f"{PREFIX}/openapi.json", f"{PREFIX}/docs"}


def undeclared(client: TestClient) -> list[str | None]:
    found = []
    for context in iter_route_contexts(client.app.routes):
        route = context.route
        rules = set(calls(route.dependant)) if isinstance(route, APIRoute) else set()
        if not ACCESS_RULES & rules and context.path not in DOCUMENTATION:
            found.append(context.path)
    return found


def test_every_route_says_who_may_call_it(client: TestClient) -> None:
    assert undeclared(client) == []


def test_a_forgotten_route_is_found(client: TestClient) -> None:
    router = APIRouter()
    router.get("/forgotten")(lambda: None)
    outer = APIRouter()
    outer.include_router(router)
    client.app.include_router(outer, prefix=PREFIX)
    client.app.mount("/files", lambda: None)

    assert undeclared(client) == ["/api/forgotten", "/files"]


def test_no_answer_carries_personal_data(client: TestClient) -> None:
    models = client.get(f"{PREFIX}/openapi.json").json()["components"]["schemas"]
    fields = {
        f"{name}.{field}" for name, model in models.items() for field in model.get("properties", {})
    }

    assert {field for field in fields if field.split(".")[1] in WATCHED} == ALLOWED


def test_every_path_is_under_the_prefix(client: TestClient) -> None:
    assert all(
        path.startswith(PREFIX) for path in client.get(f"{PREFIX}/openapi.json").json()["paths"]
    )


@pytest.mark.parametrize(("environment", "expected"), [("development", 200), ("production", 404)])
def test_interactive_documentation_is_only_for_development(
    make_client, tmp_path, environment, expected
) -> None:
    settings = {
        "app_env": environment,
        "database_url": f"sqlite:///{tmp_path / 'docs.db'}",
        "auth_mode": "password",
        "public_url": "https://example.test",
        "session_secret": "x" * 40,
        "cron_secret": "y" * 40,
        "client_ip_header": "x-vercel-forwarded-for",
    }
    assert make_client(**settings).get(f"{PREFIX}/docs").status_code == expected
