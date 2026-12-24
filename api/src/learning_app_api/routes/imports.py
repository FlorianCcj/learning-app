from typing import Annotated
from urllib.parse import unquote
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response, status
from pydantic import BaseModel, ConfigDict
from starlette.concurrency import run_in_threadpool

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now, set_cookie
from learning_app_api.domain.imports.reading import Reason
from learning_app_api.routes.errors import errors
from learning_app_api.routes.labels import Names
from learning_app_api.routes.texts import Name
from learning_app_api.services import imports
from learning_app_api.services.context import AccountRequired, NotFound, Refused

router = APIRouter(prefix="/imports")

BYTES_PER_MB = 1_000_000


class NoteAnswer(BaseModel):
    """Something in the file that did not become a card, or that is good to know."""

    model_config = ConfigDict(from_attributes=True)

    reason: Reason
    line: int
    text: str


class ImportedCardAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    line: int
    front: str
    back: str


class ImportedLabelsModel(BaseModel):
    """For the deck, for when it is published, and for its cards."""

    model_config = ConfigDict(from_attributes=True)

    deck: Names = []
    public_tags: Names = []
    all_cards: Names = []
    # Also the labels that each card carries in the file.
    each_card: bool = True


class PreviewAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    deck_name: str
    separator: str | None
    converted: bool
    to_create: int
    duplicates: int
    first_cards: list[ImportedCardAnswer]
    labels: ImportedLabelsModel
    card_labels: list[str]
    notes: list[NoteAnswer]


class Confirmation(BaseModel):
    """`deck_id`: a deck that exists. Otherwise `deck_name` names a new one."""

    deck_id: UUID | None = None
    deck_name: Name | None = None
    keep_duplicates: bool = False
    labels: ImportedLabelsModel = ImportedLabelsModel()


class ReportAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    deck_id: UUID
    deck_name: str
    card_count: int
    created: int
    notes: list[NoteAnswer]


FILE = {"schema": {"type": "string", "format": "binary"}}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses=errors(AccountRequired, NotFound),
    openapi_extra={
        "requestBody": {"required": True, "content": {"application/octet-stream": FILE}}
    },
)
async def start_import(
    context: CurrentContext,
    person: Visitor,
    request: Request,
    response: Response,
    # Percent-encoded. In a header, because addresses end up in logs.
    x_file_name: Annotated[str, Header()],
    separator: str | None = None,
    deck_id: UUID | None = None,
) -> PreviewAnswer:
    content = await _receive(request, context.settings.import_max_mb)
    started = await run_in_threadpool(
        imports.start_import,
        context,
        person,
        content,
        file_name=unquote(x_file_name),
        separator=separator,
        deck_id=deck_id,
        now=now(),
    )
    if started.new_session:
        set_cookie(response, started.new_session, context.settings)
    return PreviewAnswer.model_validate(started.preview)


class AnkiDeckAnswer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created: int


class AnkiReportAnswer(BaseModel):
    """One new deck per deck of the package that has cards (D-10)."""

    model_config = ConfigDict(from_attributes=True)

    decks: list[AnkiDeckAnswer]
    notes: list[NoteAnswer]


@router.post(
    "/anki",
    status_code=status.HTTP_201_CREATED,
    responses=errors(AccountRequired, NotFound),
    openapi_extra={
        "requestBody": {"required": True, "content": {"application/octet-stream": FILE}}
    },
)
async def import_anki(
    context: CurrentContext,
    person: Visitor,
    request: Request,
    response: Response,
    x_file_name: Annotated[str, Header()],
) -> AnkiReportAnswer:
    """Created at once, without a preview: there is no destination to choose."""
    content = await _receive(request, context.settings.import_max_mb)
    report = await run_in_threadpool(
        imports.import_anki,
        context,
        person,
        content,
        file_name=unquote(x_file_name),
        now=now(),
    )
    if report.new_session:
        set_cookie(response, report.new_session, context.settings)
    return AnkiReportAnswer.model_validate(report)


@router.get("/{import_id}", responses=errors(NotFound))
def preview_import(
    context: CurrentContext, person: Visitor, import_id: UUID, deck_id: UUID | None = None
) -> PreviewAnswer:
    preview = imports.preview_import(context, person, import_id, deck_id=deck_id, now=now())
    return PreviewAnswer.model_validate(preview)


@router.post("/{import_id}/confirmation", responses=errors(NotFound))
def confirm_import(
    context: CurrentContext, person: Visitor, import_id: UUID, choice: Confirmation
) -> ReportAnswer:
    report = imports.confirm_import(
        context,
        person,
        import_id,
        deck_id=choice.deck_id,
        deck_name=choice.deck_name,
        keep_duplicates=choice.keep_duplicates,
        labels=imports.ImportedLabels(**choice.labels.model_dump()),
        now=now(),
    )
    return ReportAnswer.model_validate(report)


async def _receive(request: Request, max_mb: int) -> bytes:
    """Stops as soon as the limit is passed: the size announced by the sender proves nothing."""
    content = bytearray()
    async for chunk in request.stream():
        content += chunk
        if len(content) > max_mb * BYTES_PER_MB:
            raise Refused("file_too_big", limit=max_mb)
    return bytes(content)
