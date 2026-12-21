"""The API contract: reads the request, calls one service, shapes the answer (D-131)."""

from fastapi import APIRouter

from learning_app_api.routes import (
    cards,
    decks,
    exams,
    health,
    imports,
    instance,
    labels,
    review,
    version,
)

router = APIRouter()
router.include_router(cards.router)
router.include_router(decks.router)
router.include_router(health.router)
router.include_router(imports.router)
router.include_router(instance.router)
router.include_router(exams.router)
router.include_router(labels.router)
router.include_router(review.router)
router.include_router(version.router)
