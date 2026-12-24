from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from learning_app_api.auth.access import CurrentContext, anyone
from learning_app_api.services.health import Health, check_health

router = APIRouter()


class HealthAnswer(BaseModel):
    status: Health


@router.get("/health", dependencies=[Depends(anyone)], responses={503: {"model": HealthAnswer}})
def get_health(context: CurrentContext, response: Response) -> HealthAnswer:
    health = check_health(context)
    if health is not Health.OK:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthAnswer(status=health)
