from fastapi import APIRouter, Depends

from learning_app_api.auth.access import CurrentContext, scheduler_only
from learning_app_api.auth.session import now
from learning_app_api.services.deadlines import process_deadlines

# Not in the contract: the site never calls it.
router = APIRouter(prefix="/internal", include_in_schema=False)


# GET because Vercel's scheduler only sends that.
@router.get("/deadlines", dependencies=[Depends(scheduler_only)])
def run_deadlines(context: CurrentContext) -> dict[str, int]:
    return process_deadlines(context, now=now())
