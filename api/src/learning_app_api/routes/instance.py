from fastapi import APIRouter, Depends
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, anyone

router = APIRouter()


class Instance(BaseModel):
    """The settings of this instance that the site has to show. Nothing private."""

    import_max_mb: int
    # A fake Google, where anyone enters under any name.
    fake_sign_in: bool
    pseudonym_max_chars: int
    # Proposed for a reading link; null when there are none (D-97, D-119).
    reading_link_days: int | None
    reading_link_uses: int | None
    # Proposed for a link to enter a group (D-95).
    invite_link_days: int
    invite_link_uses: int
    # Told before making a public deck private "later" (D-72).
    deck_private_grace_days: int
    public_tags_max: int


@router.get("/instance", dependencies=[Depends(anyone)])
def get_instance(context: CurrentContext) -> Instance:
    settings = context.settings
    return Instance(
        import_max_mb=settings.import_max_mb,
        fake_sign_in=settings.auth_mode == "mock",
        pseudonym_max_chars=settings.pseudonym_max_chars,
        reading_link_days=settings.reading_link_days if settings.anonymous_enabled else None,
        reading_link_uses=settings.reading_link_uses if settings.anonymous_enabled else None,
        invite_link_days=settings.invite_link_days,
        invite_link_uses=settings.invite_link_uses,
        deck_private_grace_days=settings.deck_private_grace_days,
        public_tags_max=settings.public_tags_max,
    )
