"""The API contract: reads the request, calls one service, shapes the answer (D-131)."""

from fastapi import APIRouter

from learning_app_api.routes import (
    account_deletion,
    administrators,
    auth,
    cards,
    catalog,
    class_tracking,
    decks,
    exams,
    exports,
    group_links,
    groups,
    health,
    imports,
    instance,
    labels,
    me,
    notifications,
    reading_links,
    reports,
    review,
    selection,
    shared_cards,
    sharing,
    transfers,
    version,
)

router = APIRouter()
router.include_router(cards.router)
router.include_router(catalog.router)
router.include_router(exports.router)
router.include_router(reports.router)
router.include_router(transfers.router)
router.include_router(account_deletion.router)
router.include_router(administrators.router)
router.include_router(decks.router)
router.include_router(health.router)
router.include_router(imports.router)
router.include_router(instance.router)
router.include_router(exams.router)
router.include_router(groups.router)
router.include_router(group_links.router)
router.include_router(class_tracking.router)
router.include_router(auth.router)
router.include_router(labels.router)
router.include_router(me.router)
router.include_router(review.router)
router.include_router(notifications.router)
router.include_router(reading_links.router)
router.include_router(selection.router)
router.include_router(shared_cards.router)
router.include_router(sharing.router)
router.include_router(version.router)
