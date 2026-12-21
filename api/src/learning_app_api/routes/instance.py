from fastapi import APIRouter, Depends
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, anyone

router = APIRouter()


class Instance(BaseModel):
    """The settings of this instance that the site has to show. Nothing private."""

    import_max_mb: int


@router.get("/instance", dependencies=[Depends(anyone)])
def get_instance(context: CurrentContext) -> Instance:
    return Instance(import_max_mb=context.settings.import_max_mb)
