"""Turns the refusal of a use case into an answer: a code, never a sentence (D-86)."""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from learning_app_api.services.context import (
    AccountRequired,
    Conflict,
    Forbidden,
    NotFound,
    Refused,
    TooManyRequests,
    UseCaseError,
)

STATUS = {
    AccountRequired: status.HTTP_401_UNAUTHORIZED,
    Forbidden: status.HTTP_403_FORBIDDEN,
    NotFound: status.HTTP_404_NOT_FOUND,
    Conflict: status.HTTP_409_CONFLICT,
    Refused: status.HTTP_422_UNPROCESSABLE_CONTENT,
    TooManyRequests: status.HTTP_429_TOO_MANY_REQUESTS,
}


class ErrorAnswer(BaseModel):
    detail: str
    # The limit that was passed, when there is one.
    limit: int | None = None


def errors(*kinds: type[UseCaseError]) -> dict[int | str, dict[str, object]]:
    """Declares in the contract the refusals of a route. Any input can be malformed."""
    return {STATUS[kind]: {"model": ErrorAnswer} for kind in (*kinds, Refused)}


def _answer(code: int, error: ErrorAnswer) -> JSONResponse:
    return JSONResponse(error.model_dump(exclude_none=True), code)


def _use_case(_: Request, error: UseCaseError) -> JSONResponse:
    answer = _answer(STATUS[type(error)], ErrorAnswer(detail=error.code, limit=error.limit))
    if isinstance(error, TooManyRequests) and error.retry_after is not None:
        answer.headers["Retry-After"] = str(error.retry_after)
    return answer


def _malformed(_: Request, __: RequestValidationError) -> JSONResponse:
    # FastAPI's own answer repeats what was sent.
    return _answer(status.HTTP_422_UNPROCESSABLE_CONTENT, ErrorAnswer(detail="invalid_request"))


def install(app: FastAPI) -> None:
    app.add_exception_handler(UseCaseError, _use_case)
    app.add_exception_handler(RequestValidationError, _malformed)
