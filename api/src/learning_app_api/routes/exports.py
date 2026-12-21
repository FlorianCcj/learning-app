"""Files made at once and never kept (D-142): all my data, or one deck for Anki (D-25)."""

from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Response
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from learning_app_api.auth.access import CurrentContext, Visitor
from learning_app_api.auth.session import now
from learning_app_api.routes.errors import errors
from learning_app_api.services import exports
from learning_app_api.services.context import AccountRequired, NotFound

router = APIRouter()


def _attachment(name: str) -> str:
    """The name as it is, for browsers that read it; a plain one for the others."""
    plain = "".join(c if c.isascii() and (c.isalnum() or c in "-_. ") else "_" for c in name)
    return f"attachment; filename=\"{plain}\"; filename*=UTF-8''{quote(name)}"


@router.get(
    "/me/export",
    responses=errors(AccountRequired)
    | {200: {"content": {"application/json": {"schema": {"type": "object"}}}}},
)
def export_my_data(context: CurrentContext, person: Visitor) -> StreamingResponse:
    """My decks, my cards, my labels, my progress (CA-52): nobody else's personal details."""
    pieces = exports.export_my_data(context, person, now=now())
    day = now().date().isoformat()
    return StreamingResponse(
        pieces,
        media_type="application/json",
        headers={"Content-Disposition": _attachment(f"learning-app-{day}.json")},
    )


@router.get(
    "/decks/{deck_id}/anki",
    responses=errors(AccountRequired, NotFound)
    | {200: {"content": {"application/octet-stream": {"schema": {"type": "string"}}}}},
)
async def export_deck_to_anki(context: CurrentContext, person: Visitor, deck_id: UUID) -> Response:
    """A deck I can read, for Anki, without the progress (CA-53)."""
    found = await run_in_threadpool(
        exports.export_deck_to_anki, context, person, deck_id, now=now()
    )
    return Response(
        found.content,
        media_type="application/octet-stream",
        headers={"Content-Disposition": _attachment(f"{found.name}.apkg")},
    )
