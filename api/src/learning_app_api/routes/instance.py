from fastapi import APIRouter, Depends
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, anyone

router = APIRouter()


class Instance(BaseModel):
    """The settings of this instance that the site has to show. Nothing private."""

    import_max_mb: int
    # A fake Google, where anyone enters under any name.
    fake_sign_in: bool
    # What the sign-in page offers.
    password_sign_in: bool
    google_sign_in: bool
    # Sharing and inviting accept an address, not only a pseudonym (D-163).
    share_by_address: bool
    password_min_chars: int
    # Declared by whoever signs up, with the text that sets it (D-89, D-90).
    min_age: int
    min_age_law: str
    min_age_law_url: str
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
        password_sign_in=settings.password_sign_in,
        google_sign_in=settings.auth_mode == "google",
        share_by_address=settings.share_by_address,
        password_min_chars=settings.password_min_chars,
        min_age=settings.min_age,
        min_age_law=settings.min_age_law,
        min_age_law_url=str(settings.min_age_law_url),
        pseudonym_max_chars=settings.pseudonym_max_chars,
        reading_link_days=settings.reading_link_days if settings.anonymous_enabled else None,
        reading_link_uses=settings.reading_link_uses if settings.anonymous_enabled else None,
        invite_link_days=settings.invite_link_days,
        invite_link_uses=settings.invite_link_uses,
        deck_private_grace_days=settings.deck_private_grace_days,
        public_tags_max=settings.public_tags_max,
    )
