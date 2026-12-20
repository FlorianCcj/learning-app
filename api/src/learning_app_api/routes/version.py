from fastapi import APIRouter, Depends
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, anyone

router = APIRouter()


class Version(BaseModel):
    """What is running. Set at build time from git (D-122); public, like the repository."""

    version: str
    commit: str | None


@router.get("/version", dependencies=[Depends(anyone)])
def get_version(context: CurrentContext) -> Version:
    return Version(version=context.settings.app_version, commit=context.settings.app_commit)
