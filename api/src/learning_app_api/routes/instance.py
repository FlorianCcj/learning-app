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


@router.get("/instance", dependencies=[Depends(anyone)])
def get_instance(context: CurrentContext) -> Instance:
    settings = context.settings
    return Instance(
        import_max_mb=settings.import_max_mb,
        fake_sign_in=settings.auth_mode == "mock",
        pseudonym_max_chars=settings.pseudonym_max_chars,
    )
