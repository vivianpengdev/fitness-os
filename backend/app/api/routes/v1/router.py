from fastapi import APIRouter

from app.api.routes.v1 import (
    auth,
    events,
    health_scores,
    oauth,
    summaries,
    sync,
    timeseries,
    users,
)
from app.config import get_settings


settings = get_settings()

router = APIRouter(prefix=settings.api_v1_prefix)

router.include_router(auth.router)
router.include_router(users.router)
router.include_router(oauth.router)
router.include_router(sync.router)
router.include_router(timeseries.router)
router.include_router(events.router)
router.include_router(health_scores.router)
router.include_router(summaries.router)
