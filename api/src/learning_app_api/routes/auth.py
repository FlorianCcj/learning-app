from typing import Annotated
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from learning_app_api.auth import google, sign_in
from learning_app_api.auth.access import CurrentContext, Visitor, anyone
from learning_app_api.auth.limits import address_of
from learning_app_api.auth.session import forget_cookie, now, read_cookie, set_cookie
from learning_app_api.auth.sign_in import SigningIn
from learning_app_api.domain.accounts import (
    EMAIL_MAX_CHARS,
    PASSWORD_MAX_TYPED,
    Identity,
    clean_email,
)
from learning_app_api.routes.errors import errors
from learning_app_api.routes.texts import Name
from learning_app_api.services import accounts
from learning_app_api.services.context import AccountRequired, Context, NotFound, TooManyRequests
from learning_app_api.services.limits import count_recovery_address, count_sign_in_address
from learning_app_api.services.recovery_codes import RecoveryCodes, State
from learning_app_api.services.sessions import close_session

router = APIRouter(prefix="/auth")

# Pages of the site.
SIGN_IN_PAGE = "/sign-in"
MOCK_PAGE = "/sign-in/mock"
WELCOME_PAGE = "/sign-in/welcome"

# Far more than the longest address of a page to find again.
DESTINATION_MAX_CHARS = 2000
Destination = Annotated[str, Field(max_length=DESTINATION_MAX_CHARS)]
Email = Annotated[str, Field(max_length=EMAIL_MAX_CHARS)]
Password = Annotated[SecretStr, Field(max_length=PASSWORD_MAX_TYPED)]
# Far more than a code, with whatever spaces or dashes are typed in it.
RECOVERY_CODE_MAX_TYPED = 100


class MockPerson(BaseModel):
    email: Email


class Pending(BaseModel):
    """Someone Google knows and the app does not, yet. Only they can see it."""

    model_config = ConfigDict(from_attributes=True)

    email: str
    min_age: int
    min_age_law: str
    min_age_law_url: str


class NewAccount(BaseModel):
    age_declared: bool
    pseudonym: Name
    first_name: Name = ""
    last_name: Name = ""


class SignUp(BaseModel):
    age_declared: bool
    pseudonym: Name
    email: Email
    password: Password
    # The page to find again.
    destination: Destination | None = None


class SignIn(BaseModel):
    # A pseudonym, or an address, which is the longer of the two.
    identifier: Email
    password: Password
    destination: Destination | None = None


class NewPassword(BaseModel):
    current_password: Password
    new_password: Password


class Recovery(BaseModel):
    # As in SignIn.
    identifier: Email
    recovery_code: Annotated[SecretStr, Field(max_length=RECOVERY_CODE_MAX_TYPED)]
    new_password: Password
    destination: Destination | None = None


class TypedAgain(BaseModel):
    current_password: Password


class SignedInAnswer(BaseModel):
    """The page where to go next."""

    destination: str


class SignedInWithCodes(SignedInAnswer):
    recovery_codes: list[str]


class RecoveryCodesAnswer(BaseModel):
    state: State
    recovery_codes: list[str]


# Followed by the browser as links, never called by the site: not in the contract.
@router.get("/start", dependencies=[Depends(anyone)], include_in_schema=False)
def start(
    context: CurrentContext, destination: Annotated[str | None, Query(alias="next")] = None
) -> Response:
    wanted = sign_in.safe_destination(destination)
    if context.settings.auth_mode == "off":
        return _go(wanted)
    if context.settings.auth_mode == "password":
        return _go(f"{SIGN_IN_PAGE}?{urlencode({'next': wanted})}")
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


@router.post(
    "/sign-up",
    status_code=status.HTTP_201_CREATED,
    responses=errors(NotFound, TooManyRequests),
)
def sign_up(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    response: Response,
    asked: SignUp,
) -> SignedInWithCodes:
    _password_door(context, request)
    signed_in = accounts.sign_up(
        context,
        visitor=visitor,
        age_declared=asked.age_declared,
        pseudonym=asked.pseudonym,
        email=asked.email,
        password=asked.password.get_secret_value(),
        now=now(),
    )
    return _arrive_with_codes(response, context, signed_in, asked.destination)


@router.post("/sign-in", responses=errors(NotFound, TooManyRequests))
def sign_in_with_password(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    response: Response,
    asked: SignIn,
) -> SignedInAnswer:
    """The answer never tells whether the account exists (D-159)."""
    _password_door(context, request)
    signed_in = accounts.sign_in_with_password(
        context,
        identifier=asked.identifier,
        password=asked.password.get_secret_value(),
        visitor=visitor,
        now=now(),
    )
    destination = sign_in.safe_destination(asked.destination)
    return SignedInAnswer(destination=_arrive(response, context, signed_in, destination))


@router.put(
    "/password",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=errors(AccountRequired, NotFound, TooManyRequests),
)
def change_password(
    context: CurrentContext,
    person: Visitor,
    request: Request,
    response: Response,
    asked: NewPassword,
) -> None:
    """Signs the other devices out; this one gets a new session (D-160)."""
    _password_door(context, request)
    token = accounts.change_password(
        context,
        person,
        current=asked.current_password.get_secret_value(),
        new=asked.new_password.get_secret_value(),
        now=now(),
    )
    set_cookie(response, token, context.settings)


@router.post("/recovery", responses=errors(NotFound, TooManyRequests))
def recover_account(
    context: CurrentContext,
    visitor: Visitor,
    request: Request,
    response: Response,
    asked: Recovery,
) -> SignedInWithCodes:
    """The answer never tells whether the account exists (D-159)."""
    _recovery_door(context, request)
    signed_in = accounts.recover_account(
        context,
        identifier=asked.identifier,
        code=asked.recovery_code.get_secret_value(),
        new=asked.new_password.get_secret_value(),
        visitor=visitor,
        now=now(),
    )
    return _arrive_with_codes(response, context, signed_in, asked.destination)


@router.post("/recovery-codes", responses=errors(AccountRequired, NotFound, TooManyRequests))
def see_recovery_codes(
    context: CurrentContext,
    person: Visitor,
    request: Request,
    response: Response,
    asked: TypedAgain,
) -> RecoveryCodesAnswer:
    """Not a GET: the password goes with it, and never in an address."""
    _password_door(context, request)
    password = asked.current_password.get_secret_value()
    codes = accounts.see_recovery_codes(context, person, password=password, now=now())
    return _codes(response, codes)


@router.put("/recovery-codes", responses=errors(AccountRequired, NotFound, TooManyRequests))
def renew_recovery_codes(
    context: CurrentContext,
    person: Visitor,
    request: Request,
    response: Response,
    asked: TypedAgain,
) -> RecoveryCodesAnswer:
    """The former ones do not work any more (D-160)."""
    _password_door(context, request)
    password = asked.current_password.get_secret_value()
    codes = accounts.renew_recovery_codes(context, person, password=password, now=now())
    return _codes(response, codes)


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


def _password_door(context: Context, request: Request) -> None:
    """Closed when the instance signs in another way, and to an address that asks too much."""
    count_sign_in_address(context, _address_at_the_door(context, request), now=now())


def _recovery_door(context: Context, request: Request) -> None:
    """The same, counted apart: sign-ins never close it (D-160)."""
    count_recovery_address(context, _address_at_the_door(context, request), now=now())


def _address_at_the_door(context: Context, request: Request) -> str:
    if not context.settings.password_sign_in:
        raise NotFound("not_found")
    return address_of(request, context.settings)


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


def _arrive_with_codes(
    answer: Response, context: Context, signed_in: accounts.SignedIn, asked: str | None
) -> SignedInWithCodes:
    _keep_nowhere(answer)
    destination = _arrive(answer, context, signed_in, sign_in.safe_destination(asked))
    return SignedInWithCodes(destination=destination, recovery_codes=list(signed_in.recovery_codes))


def _codes(answer: Response, codes: RecoveryCodes) -> RecoveryCodesAnswer:
    _keep_nowhere(answer)
    return RecoveryCodesAnswer(state=codes.state, recovery_codes=list(codes.codes))


def _keep_nowhere(answer: Response) -> None:
    """Neither the browser nor a proxy keeps an answer that carries codes."""
    answer.headers["cache-control"] = "no-store"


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
