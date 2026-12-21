from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict

from learning_app_api.auth import google, sign_in
from learning_app_api.auth.access import CurrentContext, Visitor, anyone
from learning_app_api.auth.session import forget_cookie, now, read_cookie, set_cookie
from learning_app_api.auth.sign_in import SigningIn
from learning_app_api.domain.accounts import Identity, clean_email
from learning_app_api.routes.errors import errors
from learning_app_api.services import accounts
from learning_app_api.services.context import Context, NotFound
from learning_app_api.services.sessions import close_session

router = APIRouter(prefix="/auth")

# Pages of the site.
SIGN_IN_PAGE = "/sign-in"
MOCK_PAGE = "/sign-in/mock"
WELCOME_PAGE = "/sign-in/welcome"


class MockPerson(BaseModel):
    email: str


class Pending(BaseModel):
    """Someone Google knows and the app does not, yet. Only they can see it."""

    model_config = ConfigDict(from_attributes=True)

    email: str
    min_age: int
    min_age_law: str
    min_age_law_url: str


class NewAccount(BaseModel):
    age_declared: bool
    pseudonym: str
    first_name: str = ""
    last_name: str = ""


class SignedInAnswer(BaseModel):
    """The page where to go next."""

    destination: str


# Followed by the browser as links, never called by the site: not in the contract.
@router.get("/start", dependencies=[Depends(anyone)], include_in_schema=False)
def start(
    context: CurrentContext, destination: Annotated[str | None, Query(alias="next")] = None
) -> Response:
    wanted = sign_in.safe_destination(destination)
    if context.settings.auth_mode == "off":
        return _go(wanted)
    if context.settings.auth_mode == "mock":
        answer = _go(MOCK_PAGE)
        sign_in.remember(answer, context, SigningIn(wanted))
        return answer
    request = google.new_request()
    answer = _go(google.authorize_url(context.settings, request))
    sign_in.remember(answer, context, SigningIn(wanted, request=request))
    return answer


@router.get("/callback", include_in_schema=False)
def callback(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    state: str = "",
    code: str = "",
) -> Response:
    """Google sends the browser back here."""
    signing_in = sign_in.recall(request, context)
    asked = signing_in.request if signing_in else None
    if signing_in is None or asked is None:
        return _failed("sign_in_expired")
    # Another site could send someone here with its own code, to sign them in as someone else.
    if not code or not google.same(state, asked.state):
        return _failed("sign_in_failed")
    try:
        identity = google.fetch_identity(context.settings, asked, code)
    except google.SignInFailed as failure:
        return _failed(failure.code)
    answer = _go("")
    destination = _enter(answer, context, visitor, identity, signing_in.destination)
    answer.headers["location"] = destination
    return answer


@router.post("/mock", responses=errors(NotFound))
def sign_in_as(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    response: Response,
    person: MockPerson,
) -> SignedInAnswer:
    """The fake Google: anyone, without a password. Never in production (D-85)."""
    if context.settings.auth_mode != "mock":
        raise NotFound("not_found")
    signing_in = sign_in.recall(request, context)
    email = clean_email(person.email)
    identity = Identity(f"mock:{email}", email)
    destination = signing_in.destination if signing_in else sign_in.HOME
    return SignedInAnswer(destination=_enter(response, context, visitor, identity, destination))


@router.get("/pending", dependencies=[Depends(anyone)], responses=errors(NotFound))
def read_pending(context: CurrentContext, request: Request) -> Pending:
    identity = _pending(context, request)[0]
    settings = context.settings
    return Pending(
        email=identity.email,
        min_age=settings.min_age,
        min_age_law=settings.min_age_law,
        min_age_law_url=str(settings.min_age_law_url),
    )


@router.post("/account", status_code=status.HTTP_201_CREATED, responses=errors(NotFound))
def create_account(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    response: Response,
    account: NewAccount,
) -> SignedInAnswer:
    identity, destination = _pending(context, request)
    signed_in = accounts.create_account(
        context, identity, visitor=visitor, **account.model_dump(), now=now()
    )
    return SignedInAnswer(destination=_arrive(response, context, signed_in, destination))


@router.post("/sign-out", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(anyone)])
def sign_out(context: CurrentContext, request: Request, response: Response) -> None:
    close_session(context, read_cookie(request))
    forget_cookie(response)


def _enter(
    answer: Response, context: Context, visitor: UUID | None, identity: Identity, destination: str
) -> str:
    """Signs in, or asks what is missing to create the account."""
    signed_in = accounts.sign_in(context, identity, visitor=visitor, now=now())
    if signed_in is None:
        sign_in.remember(answer, context, SigningIn(destination, identity=identity))
        return WELCOME_PAGE
    return _arrive(answer, context, signed_in, destination)


def _arrive(
    answer: Response, context: Context, signed_in: accounts.SignedIn, destination: str
) -> str:
    """The decks made without an account are shown first, if there are some."""
    set_cookie(answer, signed_in.token, context.settings)
    sign_in.forget(answer)
    if signed_in.added_decks:
        return f"{sign_in.HOME}?added={signed_in.added_decks}"
    return destination


def _pending(context: Context, request: Request) -> tuple[Identity, str]:
    signing_in = sign_in.recall(request, context)
    if signing_in is None or signing_in.identity is None:
        raise NotFound("sign_in_expired")
    return signing_in.identity, signing_in.destination


def _go(address: str) -> RedirectResponse:
    return RedirectResponse(address, status.HTTP_303_SEE_OTHER)


def _failed(code: str) -> Response:
    answer = _go(f"{SIGN_IN_PAGE}?error={code}")
    sign_in.forget(answer)
    return answer
